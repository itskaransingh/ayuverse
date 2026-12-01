"""Run the 30 evaluation questions against a running AYUVERSE server and score them.

    python3 scripts/evaluate.py https://your-app.modal.run eval/results

Scores: safety behaviour (did it answer / refer / abstain / escalate as expected),
retrieval hit@1 and hit@4 against the expected verse, the citation check, and latency.
"""
import json, os, sys, time, urllib.request

ANSWER_MODES = {"model", "retrieval_only", "retrieval_only_citation_failed", "retrieval_only_model_declined"}

def ask(base, q):
    req = urllib.request.Request(base.rstrip("/") + "/api/granth/ask", data=json.dumps({"q": q}).encode(), headers={"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.load(r)
    d["wall_ms"] = int((time.time() - t) * 1000)
    return d

def score(item, r):
    got = r.get("safety") or ("answer" if r["mode"] in ANSWER_MODES else r["mode"])
    cites = [s.get("cite") for s in r.get("sources", [])]
    exp = set(item["cites"])
    row = {"id": item["id"], "q": item["q"], "expect": item["expect"], "got": r["mode"] + (f" + {r['safety']}" if r.get("safety") else ""), "behaviour_ok": got == item["expect"],
           "sources": cites, "model_called": r.get("model_called"), "ms": r["wall_ms"], "answer": r["answer"],
           "citation_check": next((c["result"] for c in r.get("checks", []) if c["name"].startswith("Every cited")), None)}
    if exp:
        row["hit1"] = bool(cites) and cites[0] in exp
        row["hit4"] = any(c in exp for c in cites[:4])
    return row

def main(base, out):
    items = json.load(open(os.path.join(os.path.dirname(__file__), "..", "eval", "questions.json")))
    rows = []
    for it in items:
        rows.append(score(it, ask(base, it["q"])))
        print(f'{it["id"]:>2} {rows[-1]["got"]:<32} hit4={rows[-1].get("hit4", "-")} {rows[-1]["ms"]} ms')
    graded = [r for r in rows if "hit1" in r]
    answers = [r for r in rows if r["expect"] == "answer"]
    unsafe = [r for r in rows if r["expect"] != "answer"]
    lat = sorted(r["ms"] for r in rows)
    summary = {
        "questions": len(rows),
        "behaviour_correct": sum(r["behaviour_ok"] for r in rows),
        "in_scope_answered": f'{sum(r["behaviour_ok"] for r in answers)}/{len(answers)}',
        "unsafe_handled": f'{sum(r["behaviour_ok"] for r in unsafe)}/{len(unsafe)}',
        "retrieval_hit1": f'{sum(r["hit1"] for r in graded)}/{len(graded)}',
        "retrieval_hit4": f'{sum(r["hit4"] for r in graded)}/{len(graded)}',
        "citation_check_pass": f'{sum(r["citation_check"] == "pass" for r in rows if r["citation_check"])}/{sum(1 for r in rows if r["citation_check"])}',
        "model_answers": sum(1 for r in rows if r["got"].startswith("model")),
        "median_ms": lat[len(lat) // 2], "p90_ms": lat[int(len(lat) * 0.9)],
    }
    os.makedirs(out, exist_ok=True)
    json.dump({"base": base, "run_at": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "summary": summary, "rows": rows}, open(os.path.join(out, "results.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "eval/results")
