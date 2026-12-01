"""Deploy AYUVERSE on Modal: the web app (FastAPI + static pages) and AyurParam (llama.cpp server).

    modal deploy deploy/modal_app.py

Needs a Modal secret named "huggingface" holding HF_TOKEN (to download the AyurParam weights).
After the first deploy, set AYURPARAM_URL on the web function to the printed llm URL (see README).
Status: written, not yet run end to end.
"""
import os, subprocess
import modal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_REPO = os.environ.get("AYURPARAM_REPO", "arunmcops/AyurParam-GGUF")  # community GGUF of bharatgenai/AyurParam (not gated)
MODEL_FILE = os.environ.get("AYURPARAM_FILE", "AyurParam-Q4_K_M.gguf")

app = modal.App("ayuverse")

# ---------- AyurParam behind an OpenAI-compatible endpoint
llm_image = (modal.Image.debian_slim(python_version="3.11")
             .pip_install("llama-cpp-python[server]==0.3.2", "huggingface_hub")
             .run_commands(f"python -c \"from huggingface_hub import hf_hub_download as d; d('{MODEL_REPO}', '{MODEL_FILE}', local_dir='/models')\"",
                           secrets=[modal.Secret.from_name("huggingface")]))

@app.function(image=llm_image, cpu=4, memory=8192, scaledown_window=300, timeout=600)
@modal.concurrent(max_inputs=4)
@modal.web_server(8000, startup_timeout=300)
def llm():
    subprocess.Popen(["python", "-m", "llama_cpp.server", "--model", f"/models/{MODEL_FILE}",
                      "--host", "0.0.0.0", "--port", "8000", "--n_ctx", "4096"])

# ---------- Web app: FastAPI API + Saathi, Console, Granth, Pramana pages
web_image = (modal.Image.debian_slim(python_version="3.11")
             .apt_install("curl")
             .pip_install_from_requirements(os.path.join(ROOT, "requirements.txt"))
             .add_local_dir(ROOT, "/app", copy=True, ignore=[".git", "data/raw", "data/*.db", "**/__pycache__"])
             .run_commands("cd /app && ./scripts/build_corpus.sh"))

@app.function(image=web_image, scaledown_window=900,
              secrets=[modal.Secret.from_dict({"AYUVERSE_DB": "/tmp/ayuverse.db", "AYURPARAM_URL": os.environ.get("AYURPARAM_URL", "")})])
@modal.concurrent(max_inputs=50)
@modal.asgi_app()
def web():
    import sys
    sys.path.insert(0, "/app/backend")
    from ayuverse.api import app as fastapi_app
    return fastapi_app
