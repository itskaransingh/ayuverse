"""Deploy AYUVERSE on Modal: the web app (FastAPI + built React app) and AyurParam (llama.cpp server).

    pip install modal
    modal deploy deploy/modal_app.py                                   # first deploy prints both URLs
    AYURPARAM_URL=https://<workspace>--ayuverse-llm.modal.run modal deploy deploy/modal_app.py

The second deploy bakes the llm URL into the web function, so Granth calls AyurParam.
Needs a Modal secret named "huggingface" holding HF_TOKEN (for Hub downloads).

Cost: both functions scale to zero (no min_containers). The llm runs on one L4 GPU (A10G if no L4 is free) and shuts down
5 minutes after its last request; the web app runs on CPU and shuts down after 15 idle minutes.
To stop everything: `modal app stop ayuverse`.
"""
import os
import subprocess

import modal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_REPO = os.environ.get("AYURPARAM_REPO", "arunmcops/AyurParam-GGUF")  # community GGUF of bharatgenai/AyurParam (not gated)
MODEL_FILE = os.environ.get("AYURPARAM_FILE", "AyurParam-Q4_K_M.gguf")
LLM_GPU = os.environ.get("AYURPARAM_GPU", "L4,A10G")  # first free one wins; "" serves on CPU (about 10x slower)

app = modal.App("ayuverse")

# ---------- AyurParam behind an OpenAI-compatible endpoint (llama.cpp's llama-server)
# The GGUF is a plain "llama" architecture with a 2048-token context. Its chat template keeps only
# user turns, so Granth puts its instructions in the user message (see backend/ayuverse/granth.py).
llm_image = (modal.Image.from_registry("ghcr.io/ggml-org/llama.cpp:server-cuda", add_python="3.11")
             .entrypoint([])
             .pip_install("huggingface_hub")
             .run_commands(f"python -c \"from huggingface_hub import hf_hub_download as d; d('{MODEL_REPO}', '{MODEL_FILE}', local_dir='/models')\"",
                           secrets=[modal.Secret.from_name("huggingface")]))

@app.function(image=llm_image, gpu=LLM_GPU.split(",") if LLM_GPU else None, cpu=4 if not LLM_GPU else 2, memory=6144,
              scaledown_window=300, timeout=600, min_containers=0)
@modal.concurrent(max_inputs=4)
@modal.web_server(8000, startup_timeout=300)
def llm():
    import time, urllib.request
    subprocess.Popen(["/app/llama-server", "--model", f"/models/{MODEL_FILE}", "--alias", "ayurparam",
                      "--host", "0.0.0.0", "--port", "8000", "--ctx-size", "2048", "--parallel", "1",
                      "--n-gpu-layers", "99" if LLM_GPU else "0"])
    # llama-server opens its port before the model is loaded and answers 503 until then.
    # Wait for /health, then send one tiny request so the first real question does not pay the warm-up.
    for _ in range(280):
        try:
            if urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=2).status == 200: break
        except Exception:
            pass
        time.sleep(1)
    req = urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions", method="POST",
                                 data=b'{"messages":[{"role":"user","content":"Namaste"}],"max_tokens":1}',
                                 headers={"Content-Type": "application/json"})
    try: urllib.request.urlopen(req, timeout=240).read()
    except Exception: pass

# ---------- Web app: FastAPI API + the prebuilt React app in web/
web_image = (modal.Image.debian_slim(python_version="3.11")
             .apt_install("curl")
             .pip_install_from_requirements(os.path.join(ROOT, "requirements.txt"))
             .add_local_dir(ROOT, "/app", copy=True,
                            ignore=[".git", "frontend", "frontend/node_modules", "data", "**/__pycache__", "**/.pytest_cache"])
             .run_commands("cd /app && ./scripts/build_corpus.sh"))

@app.function(image=web_image, scaledown_window=900, min_containers=0, timeout=300,
              secrets=[modal.Secret.from_dict({"AYUVERSE_DB": "/tmp/ayuverse.db",
                                               "AYURPARAM_URL": os.environ.get("AYURPARAM_URL", ""),
                                               "AYURPARAM_TIMEOUT": "45"})])
@modal.concurrent(max_inputs=50)
@modal.asgi_app()
def web():
    import sys, threading, urllib.request
    # Wake the GPU model as soon as anyone opens the site, so Granth's first answer does not wait for it.
    # If the model is still not up after AYURPARAM_TIMEOUT, Granth answers from the retrieved verses instead.
    url = os.environ.get("AYURPARAM_URL")
    if url:
        threading.Thread(target=lambda: urllib.request.urlopen(url.rstrip("/") + "/health", timeout=200), daemon=True).start()
    sys.path.insert(0, "/app/backend")
    from ayuverse.api import app as fastapi_app
    return fastapi_app
