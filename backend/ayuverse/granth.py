"""Granth: cited answers from the classics, with abstention and a citation check."""
import os, re, time, uuid, httpx
from .retrieval import index
from .safety import gate

LLM_URL = os.environ.get("AYURPARAM_URL", "")  # OpenAI-compatible base URL of the Modal llama.cpp server
LLM_TIMEOUT = float(os.environ.get("AYURPARAM_TIMEOUT", "60"))
MIN_SCORE = 2.0  # BM25 score of the best curated card below which we abstain
DISCLAIMER = "For learning and clinical reference. It does not replace a qualified Vaidya's examination."

SYSTEM = ("You are Granth, an Ayurveda reference assistant. Answer ONLY from the numbered sources. "
          "After each sentence put the source number in square brackets, like [1]. "
          "If the sources do not answer the question, reply exactly: NOT IN SOURCES. "
          "Never give a dose, never claim a cure, never advise on medicines. Keep it under 90 words.")

def _prompt(q, hits):
    src = "\n".join(f"[{i+1}] {h['cite']}: {h['iast']} (meaning: {h['gist'] or 'see verse'})" for i, h in enumerate(hits))
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Sources:\n{src}\n\nQuestion: {q}"}]

def call_llm(messages):
    if not LLM_URL: return None, "model endpoint not configured"
    try:
        r = httpx.post(LLM_URL.rstrip("/") + "/v1/chat/completions",
                       json={"messages": messages, "temperature": 0.1, "max_tokens": 220}, timeout=LLM_TIMEOUT)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip(), None
    except Exception as e:
        return None, f"model unavailable ({type(e).__name__})"

def check_citations(text, n):
    """Every sentence must carry a valid [k] marker pointing at a retrieved passage."""
    sents = [s for s in re.split(r"(?<=[.!?।])\s+", text) if s.strip()]
    cited = [s for s in sents if re.search(r"\[(\d+)\]", s)]
    nums = {int(x) for x in re.findall(r"\[(\d+)\]", text)}
    bad = [x for x in nums if x < 1 or x > n]
    return {"sentences": len(sents), "cited_sentences": len(cited), "invalid_ids": bad,
            "pass": bool(sents) and len(cited) == len(sents) and not bad}

def extractive(hits):
    # The marker goes inside each sentence ("... unctuous [1].") so the citation check counts it.
    return " ".join(f"{h['gist'].rstrip(' .')} [{i+1}]." for i, h in enumerate(hits[:3]) if h.get("gist"))

def answer(q):
    t0 = time.time(); audit = uuid.uuid4().hex[:10]
    g = gate(q)
    base = {"question": q, "audit_id": audit, "disclaimer": DISCLAIMER}
    if g and g["kind"] != "refer_with_source":
        return {**base, "mode": g["kind"], "answer": g["text"], "sources": [], "checks": [{"name": "Safety rule", "result": "applied", "detail": g["rule"]}], "model_called": False, "ms": int((time.time()-t0)*1000)}
    hits, top = index().search(q)
    curated = [h for h in hits if h.get("curated")]
    if not curated or top < MIN_SCORE:
        return {**base, "mode": "abstain", "answer": "I could not find this in the classical texts I have (Charaka Samhita, Ashtanga Hridaya, part of Sushruta Samhita). Please ask your Vaidya.",
                "sources": hits[:2], "checks": [{"name": "Retrieval confidence", "result": "low", "detail": f"best match {top:.1f} < {MIN_SCORE}"}], "model_called": False, "ms": int((time.time()-t0)*1000)}
    hits = curated[:4]
    text, err = call_llm(_prompt(q, hits))
    mode = "model"
    if text is None or "NOT IN SOURCES" in text.upper():
        text, mode = extractive(hits), ("retrieval_only" if text is None else "retrieval_only_model_declined")
    chk = check_citations(text, len(hits))
    if mode == "model" and not chk["pass"]:
        text, mode = extractive(hits), "retrieval_only_citation_failed"
        chk = check_citations(text, len(hits))
    prefix = (g["text"] + " ") if g else ""
    checks = [{"name": "Every cited ID was retrieved", "result": "pass" if not chk["invalid_ids"] else "fail"},
              {"name": "Sentences carrying a citation", "result": f"{chk['cited_sentences']} of {chk['sentences']}"},
              {"name": "Answer source", "result": "AyurParam" if mode == "model" else "retrieved verse summaries", "detail": err or ""}]
    return {**base, "mode": mode, "answer": prefix + text, "sources": hits, "checks": checks,
            "model_called": text is not None and mode == "model", "ms": int((time.time()-t0)*1000)}
