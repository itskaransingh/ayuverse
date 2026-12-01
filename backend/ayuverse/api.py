"""AYUVERSE Shodhana API: patient app (Saathi), Vaidya Console, Granth, Pramana."""
import os
from datetime import date, datetime, timedelta
from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import FileResponse
from . import store, rules, granth, pramana, seed
from .retrieval import index

app = FastAPI(title="AYUVERSE Shodhana", version="0.2")
WEB = os.path.join(os.path.dirname(__file__), "..", "..", "web")

def verse(vid):
    v = index().verses.get(vid)
    if not v: return {"id": vid}
    card = next((c for c in index().cards if c["id"] == vid), None)
    return {"id": vid, "cite": v["cite"], "devanagari": v["devanagari"], "iast": v["iast"], "gist": card["gist"] if card else None}

def by_token(token):
    c = next((c for c in store.where("courses") if c.get("token") == token), None)
    if not c: raise HTTPException(404, "Course not found")
    return c, store.get("patients", c["patient"])

def course_view(c, p, audience):
    doses = sorted(store.where("doses", c["id"]), key=lambda d: d["day"])
    checks = sorted(store.where("checkins", c["id"]), key=lambda d: d["day"])
    day = rules.course_day(c)
    alerts = [a for a in rules.course_alerts(c, doses, checks) if a["audience"] in (audience, "both")]
    stored = [a for a in store.where("alerts", c["id"]) if not a.get("resolved") and a["audience"] in (audience, "both")]
    signs, excess = rules.signs_from_checkin(checks[-1]["answers"]) if checks else ({}, False)
    meter = [{**s, "present": bool(signs.get(s["key"])) if s["who"] == "patient" else c.get("softness"), "verse": verse(s["source"])} for s in rules.SIGNS]
    msgs = sorted(store.where("messages", c["id"]), key=lambda m: m["at"])
    out = {"course": c, "patient": p, "day": day, "doses": doses, "checkins": checks, "alerts": stored + alerts,
           "signs": meter, "excess_flag": excess, "messages": msgs,
           "today_dose": next((d for d in doses if d["date"] == date.today().isoformat()), None)}
    if c.get("grade") and c.get("procedure_date"):
        plan = rules.samsarjana_plan(c["grade"], c["procedure_date"])
        meals = {m["n"]: m for m in store.where("meals", c["id"])}
        for s in plan["slots"]: s["status"] = meals.get(s["n"], {}).get("status"); s["photo"] = meals.get(s["n"], {}).get("photo")
        out["plan"] = plan
        td = c.get("therapy_days", 7); cp = rules.care_period(td)
        done = (date.today() - date.fromisoformat(c["procedure_date"])).days + 1
        out["care"] = {**cp, "day": done, "verse": verse(cp["source"])}
    if c["phase"] == "snehapana":
        out["restriction"] = {"text": "Keep these restrictions during Snehapana and for as many days afterwards as you took ghee.", "verse": verse("Ah.1.16.28")}
    if audience == "vaidya":
        out["eligibility"] = rules.eligibility(p, c["procedure"])
        out["records"] = store.where("records", c["id"])
    return out

# ---------- Patient (Saathi)
@app.get("/api/p/{token}")
def patient_home(token: str):
    c, p = by_token(token)
    v = course_view(c, p, "patient")
    v["advice"] = {k: [{**a, "verse": verse(a["source"])} for a in lst] for k, lst in rules.ADVICE.items()}
    v["red_flags"] = rules.RED_FLAGS
    v["verses"] = {k: verse(k) for k in ["Ca.1.13.22", "Ca.1.13.61", "Ca.1.13.82", "Ca.8.1.11", "Ca.1.13.58"]}
    return v

@app.post("/api/p/{token}/join")
def join(token: str, body: dict = Body(...)):
    c, p = by_token(token)
    c["joined"] = True; c["consent"] = {"share": bool(body.get("share")), "research": bool(body.get("research")), "at": store.now()}
    p["lang"] = body.get("lang", p.get("lang", "en")); store.put("patients", p); store.put("courses", c)
    store.log(c["id"], "join", body); return {"ok": True}

@app.post("/api/p/{token}/dose")
def dose_event(token: str, body: dict = Body(...)):
    c, _ = by_token(token)
    d = next((d for d in store.where("doses", c["id"]) if d["date"] == date.today().isoformat()), None)
    if not d: raise HTTPException(400, "No dose set for today. Your Vaidya sets each dose.")
    ev = body.get("event")
    if ev == "dinner_digested": d["dinner_digested"] = body.get("value")
    elif ev == "taken": d["status"] = body.get("value", "taken"); d["taken_at"] = store.now()
    elif ev == "hungry":
        d["hunger_at"] = store.now()
        if d.get("taken_at"): d["digest_min"] = int((datetime.now() - datetime.fromisoformat(d["taken_at"])).total_seconds() // 60)
    store.put("doses", d); store.log(c["id"], "dose_" + ev, body); return d

@app.post("/api/p/{token}/checkin")
def checkin(token: str, body: dict = Body(...)):
    c, _ = by_token(token)
    day = rules.course_day(c)
    doc = store.put("checkins", {"id": f"{c['id']}-ck{day}", "course": c["id"], "day": day, "answers": body, "at": store.now()})
    return {"ok": True, "checkin": doc}

@app.post("/api/p/{token}/unwell")
def unwell(token: str, body: dict = Body(...)):
    c, _ = by_token(token)
    flag = next((f for f in rules.RED_FLAGS if f["key"] == body.get("flag")), rules.RED_FLAGS[-1])
    sev = {"emergency": "critical", "urgent": "high", "message": "medium"}[flag["action"]]
    store.put("alerts", {"course": c["id"], "kind": "red_flag", "audience": "vaidya", "severity": sev,
                         "text": f"Patient reported: {flag['label']}. {body.get('note', '')}".strip(), "at": store.now(), "source": None})
    if c["phase"] == "snehapana": c["dose_hold"] = True; store.put("courses", c)
    if flag["action"] == "emergency":
        return {"action": "emergency", "text": "Stop the ghee. Call your Vaidya now, or 108 for an ambulance. Your Vaidya has been alerted."}
    return {"action": "hold", "text": "Don't take your next dose until your Vaidya replies. Your Vaidya has been alerted and will call you. If it gets worse, call 108."}

@app.post("/api/p/{token}/message")
def p_message(token: str, body: dict = Body(...)):
    c, _ = by_token(token)
    return store.put("messages", {"course": c["id"], "from": "patient", "text": body["text"][:1000], "at": store.now()})

@app.post("/api/p/{token}/meal")
def meal(token: str, body: dict = Body(...)):
    c, _ = by_token(token)
    m = next((m for m in store.where("meals", c["id"]) if m["n"] == body["n"]), {"course": c["id"], "n": body["n"]})
    m["status"] = body.get("status"); m["at"] = store.now()
    if body.get("photo"): m["photo"] = body["photo"][:600_000]  # small data URL, proof of intake
    return store.put("meals", m)

@app.post("/api/p/{token}/consent_vamana")
def consent_vamana(token: str, body: dict = Body(...)):
    c, _ = by_token(token)
    c["vamana_consent"] = {"signed": bool(body.get("agree")), "name": body.get("name"), "at": store.now()}
    return store.put("courses", c)

@app.post("/api/p/{token}/ask")
def p_ask(token: str, body: dict = Body(...)):
    by_token(token); return granth.answer(body.get("q", ""))

# ---------- Vaidya Console
@app.get("/api/v/patients")
def v_patients():
    out = []
    for c in store.where("courses"):
        p = store.get("patients", c["patient"]); v = course_view(c, p, "vaidya")
        out.append({"course": c["id"], "name": p["name"], "age": p.get("age"), "sex": p.get("sex"), "procedure": c["procedure"],
                    "phase": c["phase"], "day": v["day"], "alerts": v["alerts"],
                    "signs_present": sum(1 for s in v["signs"] if s["present"]), "signs_total": len(v["signs"])})
    return sorted(out, key=lambda r: -max([{"critical": 4, "high": 3, "medium": 2}.get(a["severity"], 1) for a in r["alerts"]] or [0]))

@app.get("/api/v/course/{cid}")
def v_course(cid: str):
    c = store.get("courses", cid)
    if not c: raise HTTPException(404)
    return course_view(c, store.get("patients", c["patient"]), "vaidya")

@app.post("/api/v/course/{cid}/dose")
def v_dose(cid: str, body: dict = Body(...)):
    c = store.get("courses", cid)
    day = rules.course_day(c)
    if day > 7: raise HTTPException(400, "Day 7 limit reached (CS Su 13/51). Re-plan the course instead.")
    d = next((d for d in store.where("doses", cid) if d["date"] == date.today().isoformat()), None) or {"course": cid, "day": day, "date": date.today().isoformat()}
    d.update({"ml": int(body["ml"]), "set_by": c.get("vaidya"), "status": "set", "note": body.get("note")})
    c["dose_hold"] = False; store.put("courses", c)
    return store.put("doses", d)

@app.post("/api/v/course/{cid}/samyak")
def v_samyak(cid: str, body: dict = Body(default={})):
    c = store.get("courses", cid); c["samyak_day"] = rules.course_day(c); c["softness"] = True; c["phase"] = "bridge"
    store.log(cid, "samyak_declared"); return store.put("courses", c)

@app.post("/api/v/course/{cid}/grade")
def v_grade(cid: str, body: dict = Body(...)):
    c = store.get("courses", cid); c["grade"] = body["grade"]; c["procedure_date"] = body.get("date", date.today().isoformat())
    c["phase"] = "samsarjana"; c.setdefault("therapy_days", rules.GRADES[body["grade"]]["days"]); store.put("courses", c)
    return rules.samsarjana_plan(c["grade"], c["procedure_date"])

@app.post("/api/v/course/{cid}/message")
def v_message(cid: str, body: dict = Body(...)):
    return store.put("messages", {"course": cid, "from": "vaidya", "text": body["text"][:1000], "at": store.now()})

@app.post("/api/v/course/{cid}/nurse")
def v_nurse(cid: str, body: dict = Body(...)):
    return store.put("records", {"course": cid, "kind": "vamana_nurse", **body, "at": store.now()})

@app.post("/api/v/alerts/{aid}/resolve")
def v_resolve(aid: str):
    a = store.get("alerts", aid); a["resolved"] = store.now(); return store.put("alerts", a)

# ---------- Granth
@app.post("/api/granth/ask")
def g_ask(body: dict = Body(...)): return granth.answer(body.get("q", ""))

@app.get("/api/granth/verse/{vid}")
def g_verse(vid: str): return verse(vid)

# ---------- Pramana
@app.get("/api/pramana/summary")
def pr_summary(): return pramana.summary()

@app.get("/api/pramana/fhir/{cid}")
def pr_fhir(cid: str):
    c = store.get("courses", cid)
    if not c.get("consent", {}).get("research"): raise HTTPException(403, "No research consent for this course")
    return pramana.fhir_bundle(c, store.get("patients", c["patient"]))

@app.post("/api/pramana/adr/{aid}")
def pr_adr(aid: str, body: dict = Body(...)):
    a = next(x for x in store.where("adrs") if x["id"] == aid); a.update(body); return store.put("adrs", a)

# ---------- Admin / demo
@app.post("/api/demo/reset")
def demo_reset(): return seed.seed()

@app.get("/api/health")
def health(): return {"ok": True, "verses": len(index().verses), "model": bool(granth.LLM_URL)}

@app.on_event("startup")
def _startup():
    if not store.where("courses"): seed.seed()
    index()

# ---------- Web app (built from frontend/ into web/). Unknown paths fall back to the single-page app.
@app.get("/{path:path}", include_in_schema=False)
def spa(path: str):
    if path.startswith("api/"): raise HTTPException(404)
    root = os.path.realpath(WEB)
    f = os.path.realpath(os.path.join(root, path))
    if path and f.startswith(root + os.sep) and os.path.isfile(f):
        return FileResponse(f)
    index_html = os.path.join(root, "index.html")
    if not os.path.isfile(index_html): raise HTTPException(404, "Web app not built. Run: cd frontend && npm ci && npm run build")
    return FileResponse(index_html)
