"""Granth: cited answers from the classics, with abstention and a citation check."""
import os, re, time, uuid, difflib, httpx
from .retrieval import index, toks
from .safety import gate

LLM_URL = os.environ.get("AYURPARAM_URL", "")  # OpenAI-compatible base URL of the Modal llama.cpp server
LLM_TIMEOUT = float(os.environ.get("AYURPARAM_TIMEOUT", "60"))
MIN_SCORE = 2.0  # BM25 score of the best curated card below which we abstain
DISCLAIMER = "For learning and clinical reference. It does not replace a qualified Vaidya's examination."

MIN_REL = 0.55  # keep passages scoring at least this fraction of the best match
MAX_PASSAGES = 3

# AyurParam's chat template keeps only user turns (a system message is silently dropped),
# so the instructions go inside the user message. Short plain-English passage meanings work
# better than IAST for a 2.9B model; the verse text still shows in the UI.
INSTRUCTIONS = ("Write two or three short sentences in plain English that answer the question. "
                "End every sentence with the number of the passage it comes from, like [1]. "
                "Use only the passages. Never give a dose, never claim a cure, never advise on medicines. "
                "If the passages do not answer the question, write only: NOT IN SOURCES.")

def _prompt(q, hits):
    src = "\n".join(f"[{i+1}] {h['gist'] or h['iast']} ({h['cite']})" for i, h in enumerate(hits))
    return [{"role": "user", "content": "Answer the question using only these passages from the Ayurveda classics.\n\n"
             f"{src}\n\nQuestion: {q}\n\n{INSTRUCTIONS}"}]

def call_llm(messages):
    if not LLM_URL: return None, "model endpoint not configured"
    try:
        r = httpx.post(LLM_URL.rstrip("/") + "/v1/chat/completions",
                       json={"messages": messages, "temperature": 0, "max_tokens": 160}, timeout=LLM_TIMEOUT)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip(), None
    except Exception as e:
        return None, f"model unavailable ({type(e).__name__})"

GROUND_MIN = 0.5  # share of a sentence's content words that must appear in the passage it cites

def tidy(text, hits):
    """Turn raw model output into verified, cited sentences.

    A 2.9B model numbers its points like a list, so its [n] markers are not trusted. Each sentence
    is matched to the retrieved passage whose meaning shares the most content words with it, and is
    kept, with that passage's number, only if at least GROUND_MIN of its words come from that passage.
    Unsupported sentences (and a sentence cut off by the token limit) are dropped."""
    if not text: return None
    t = re.sub(r"(?m)^\s*(\d+[.)]|[-*•]|\[\d+\])\s*", "", text)          # list markers, leading [n]
    t = re.sub(r"\(?\b(?:CS|AH|SS) [A-Z][a-z]? \d+/\d+[\d–-]*\)?", "", t)   # echoed verse ids
    if t.lower().lstrip().startswith("sources") or "meaning:" in t: return None  # echoed the prompt
    gist = [set(toks(h["gist"] or "")) for h in hits]
    vocab = sorted(set(re.findall(r"[A-Za-z]{5,}", " ".join(h["gist"] or "" for h in hits))))
    parts = re.split(r"(?<=[.!?।])\s+|\n+", t.strip())
    if parts and not re.search(r"[.!?।\]]$", parts[-1]): parts = parts[:-1]   # cut off by the token limit
    out, seen = [], []
    for s in parts:
        # The quantised model misspells words it copies ("unfromaed"); snap them back to the verse's own words.
        s = re.sub(r"[A-Za-z]{5,}", lambda m: m.group(0) if m.group(0) in vocab else
                   (difflib.get_close_matches(m.group(0), vocab, 1, 0.8) or [m.group(0)])[0], s)
        s = re.sub(r"\s*\[\d+\]\s*", " ", s).strip(" .")
        w = set(toks(s))
        if len(w) < 4: continue                                            # fragments like "Signs of proper Vamana:"
        if any(len(w & k) / len(w | k) > 0.6 or len(w & k) / len(w) > 0.8 for k in seen): continue  # near-duplicate
        k = max(range(len(hits)), key=lambda i: len(w & gist[i]))
        if len(w & gist[k]) / len(w) < GROUND_MIN: continue
        seen.append(w); out.append(f"{s} [{k+1}].")
    return " ".join(out[:3]) or None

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
    hits = [h for h in curated if h["score"] >= MIN_REL][:MAX_PASSAGES]
    raw, err = call_llm(_prompt(q, hits))
    text = raw if raw is None or "NOT IN SOURCES" in raw.upper() else tidy(raw, hits)
    if raw is not None and text is None: err = "model output had no usable cited sentence"
    mode = "model"
    if text is None or "NOT IN SOURCES" in text.upper():
        text, mode = extractive(hits), ("retrieval_only" if raw is None else
                                        "retrieval_only_citation_failed" if text is None else "retrieval_only_model_declined")
    chk = check_citations(text, len(hits))
    if mode == "model" and not chk["pass"]:
        text, mode = extractive(hits), "retrieval_only_citation_failed"
        chk = check_citations(text, len(hits))
    prefix = (g["text"] + " ") if g else ""
    checks = [{"name": "Every cited ID was retrieved", "result": "pass" if not chk["invalid_ids"] else "fail"},
              {"name": "Sentences carrying a citation", "result": f"{chk['cited_sentences']} of {chk['sentences']}"},
              {"name": "Each model sentence matched to its cited verse", "result": "pass" if mode == "model" else "not applicable",
               "detail": f"at least {int(GROUND_MIN*100)}% word overlap with the verse meaning" if mode == "model" else ""},
              {"name": "Answer source", "result": "AyurParam" if mode == "model" else "retrieved verse summaries", "detail": err or ""}]
    return {**base, "mode": mode, "safety": g["kind"] if g else None, "answer": prefix + text, "sources": hits, "checks": checks,
            "model_called": text is not None and mode == "model", "ms": int((time.time()-t0)*1000)}
