"""AYUVERSE Shodhana API: patient app (Saathi), Vaidya Console, Granth, Pramana."""
import os
from datetime import date, datetime, timedelta
from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import FileResponse
from . import store, rules, granth, pramana, seed, clinic, casepaper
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

def consents(c):
    """Both consents. Older demo data kept only vamana_consent."""
    out = dict(c.get("consents") or {})
    if "vamana" not in out and c.get("vamana_consent", {}).get("signed"):
        out["vamana"] = {"signed": True, "at": c["vamana_consent"].get("at"), "via": "app", "name": c["vamana_consent"].get("name")}
    for v in out.values(): v.pop("signature", None); v.pop("photo", None)  # images are fetched on their own
    return out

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
        notes = c.get("meal_notes", {})
        for s in plan["slots"]:
            s["status"] = meals.get(s["n"], {}).get("status"); s["photo"] = meals.get(s["n"], {}).get("photo")
            s["vaidya_note"] = notes.get(str(s["n"]))
        out["plan"] = plan
        td = c.get("therapy_days", 7); cp = rules.care_period(td)
        done = (date.today() - date.fromisoformat(c["procedure_date"])).days + 1
        out["care"] = {**cp, "day": done, "verse": verse(cp["source"])}
    if c["phase"] == "snehapana":
        out["restriction"] = {"text": "Keep these restrictions during Snehapana and for as many days afterwards as you took ghee.", "verse": verse("Ah.1.16.28")}
    out["consents"] = consents(c)
    if audience == "vaidya":
        out["eligibility"] = rules.eligibility(p, c["procedure"])
        out["records"] = [r for r in store.where("records", c["id"]) if r.get("kind") not in ("procedure_log", "case_paper")]
        out["log"] = store.get("records", f"{c['id']}-log")
        out["vega_types"] = [{"key": k, "label": l} for k, l in clinic.VEGA_TYPES.get(c["procedure"], clinic.VEGA_TYPES["vamana"])]
        ref = clinic.VEGA_REFERENCE.get(c["procedure"])
        out["vega_reference"] = {**ref, "verse": verse(ref["source"])} if ref and clinic.ASSUMPTIONS["show_classical_vega_counts"] else None
        out["bp_reminder_min"] = clinic.ASSUMPTIONS["bp_reminder_min"]
        cp = store.get("records", f"{c['id']}-case")
        out["case_paper"] = {k: cp.get(k) for k in ("status", "accepted_by", "accepted_at")} if cp else {"status": "none"}
    return out

# ---------- Patient (Saathi)
@app.get("/api/p/{token}")
def patient_home(token: str):
    c, p = by_token(token)
    v = course_view(c, p, "patient")
    v["advice"] = {k: [{**a, "verse": verse(a["source"])} for a in lst] for k, lst in rules.ADVICE.items()}
    v["red_flags"] = rules.RED_FLAGS
    v["panchakarma"] = {l: {**clinic.panchakarma_info(c, l)} for l in ("en", "hi")}
    v["panchakarma_verse"] = verse(clinic.PANCHAKARMA["verse"])
    v["consent_forms"] = {k: {l: clinic.consent_form(k, c, p, l) for l in ("en", "hi", "mr")} for k in clinic.CONSENT_KINDS}
    v["verses"] = {k: verse(k) for k in ["Ca.1.13.22", "Ca.1.13.61", "Ca.1.13.82", "Ca.8.1.11", "Ca.1.13.58"]}
    return v

@app.post("/api/p/{token}/join")
def join(token: str, body: dict = Body(...)):
    c, p = by_token(token)
    if not (c.get("consents") or {}).get("snehapana", {}).get("signed"):
        raise HTTPException(400, "Please sign the consent first.")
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
    elif ev == "stool_morning": d["stool_morning"] = body.get("value")
    elif ev == "between":
        d["ate_between"] = {"value": bool(body.get("value")), "what": (body.get("what") or "")[:200]}
    elif ev == "taken":
        if clinic.ASSUMPTIONS["no_stool_holds_dose"] and d.get("stool_morning") is False:
            raise HTTPException(400, "Wait until you have passed stool, or until your Vaidya says.")
        d["status"] = body.get("value", "taken"); d["taken_at"] = store.now()
    elif ev == "hungry":
        d["hunger_at"] = store.now()
        if d.get("taken_at"):  # time to real hunger after the ghee; kept as digest_min for older screens
            d["hunger_min"] = d["digest_min"] = int((datetime.now() - datetime.fromisoformat(d["taken_at"])).total_seconds() // 60)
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
    if body.get("photo"): m["photo"] = body["photo"][:1_500_000]  # small data URL, proof of intake
    return store.put("meals", m)

@app.post("/api/p/{token}/consent")
def consent(token: str, body: dict = Body(...)):
    """Digital consent modelled on the hospital Panchakarma consent form. kind: snehapana | vamana."""
    c, _ = by_token(token)
    kind = body.get("kind")
    if kind not in clinic.CONSENT_KINDS: raise HTTPException(400, "Unknown consent")
    if set(body.get("clauses") or []) != set(clinic.CLAUSE_KEYS): raise HTTPException(400, "Please tick every statement.")
    name = (body.get("name") or "").strip()
    if not name or not body.get("signature"): raise HTTPException(400, "Please type your name and sign.")
    if body.get("read_mode") not in ("self", "read_to_me"): raise HTTPException(400, "Please say how you read the form.")
    rec = {"signed": True, "via": "app", "name": name[:120], "mobile": (body.get("mobile") or "")[:20], "lang": body.get("lang", "en"),
           "read_mode": body["read_mode"], "media": bool(body.get("media")), "clauses": clinic.CLAUSE_KEYS, "at": store.now(),
           "signature": body["signature"][:200_000]}
    c.setdefault("consents", {})[kind] = rec
    if kind == "vamana": c["vamana_consent"] = {"signed": True, "name": rec["name"], "at": rec["at"]}
    store.put("courses", c); store.log(c["id"], f"consent_{kind}", {"via": "app"})
    return {"ok": True, "consents": consents(c)}

@app.post("/api/p/{token}/consent_vamana")
def consent_vamana(token: str, body: dict = Body(...)):
    """Kept for older clients: a typed name only."""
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
    if not consents(c).get("snehapana", {}).get("signed"): raise HTTPException(400, "The patient has not signed the Snehapana consent yet.")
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
    c = store.get("courses", cid)
    log = store.get("records", f"{cid}-log")
    if not (log and log.get("status") == "saved") and not [r for r in store.where("records", cid) if r.get("kind") == "vamana_nurse"]:
        raise HTTPException(400, "Save the procedure log first. The grade is chosen after the procedure.")
    c["grade"] = body["grade"]; c["procedure_date"] = body.get("date", date.today().isoformat())
    c["phase"] = "samsarjana"; c.setdefault("therapy_days", rules.GRADES[body["grade"]]["days"]); store.put("courses", c)
    return rules.samsarjana_plan(c["grade"], c["procedure_date"])

@app.post("/api/v/course/{cid}/message")
def v_message(cid: str, body: dict = Body(...)):
    return store.put("messages", {"course": cid, "from": "vaidya", "text": body["text"][:1000], "at": store.now()})

@app.post("/api/v/course/{cid}/nurse")
def v_nurse(cid: str, body: dict = Body(...)):
    return store.put("records", {"course": cid, "kind": "vamana_nurse", **body, "at": store.now()})

# ---------- Procedure log (nurse view): vegas, BP and pulse, drug, notes, as they happen.
LOG_TYPES = ("bp", "drug", "vega", "start", "end", "note")

def _log(cid):
    return store.get("records", f"{cid}-log") or {"id": f"{cid}-log", "course": cid, "kind": "procedure_log", "status": "open", "entries": []}

def _renumber(log):
    n = 0
    for e in log["entries"]:
        if e["type"] == "vega": n += 1; e["n"] = n
    log["vegas"] = n
    return log

@app.post("/api/v/course/{cid}/log")
def v_log_add(cid: str, body: dict = Body(...)):
    c = store.get("courses", cid)
    if not c: raise HTTPException(404)
    t = body.get("type")
    if t not in LOG_TYPES: raise HTTPException(400, "Unknown entry")
    log = _log(cid)
    if log["status"] == "saved": raise HTTPException(400, "This record is saved. Reopen it to add entries.")
    keep = {"bp": ("sys", "dia", "pulse"), "drug": ("name", "qty"), "vega": ("vtype", "blood", "note"), "note": ("text",), "start": (), "end": ()}[t]
    e = {"type": t, "time": body.get("time") or datetime.now().strftime("%H:%M"), "at": store.now(), **{k: body.get(k) for k in keep if body.get(k) not in (None, "")}}
    log["entries"].append(e); log["entries"].sort(key=lambda x: (x["time"], x["at"]))
    _renumber(log)
    if t == "vega" and e.get("blood") and clinic.ASSUMPTIONS["blood_in_vega_alerts"]:
        store.put("alerts", {"course": cid, "kind": "vega_blood", "audience": "vaidya", "severity": "high",
                             "text": f"Blood seen in vega {e['n']} at {e['time']}.", "at": store.now(), "source": None})
    return store.put("records", log)

@app.post("/api/v/course/{cid}/log/remove")
def v_log_remove(cid: str, body: dict = Body(...)):
    log = _log(cid)
    if log["status"] == "saved": raise HTTPException(400, "This record is saved. Reopen it first.")
    i = int(body.get("i", -1))
    if not 0 <= i < len(log["entries"]): raise HTTPException(400, "No such entry")
    log["entries"].pop(i)
    return store.put("records", _renumber(log))

@app.post("/api/v/course/{cid}/log/save")
def v_log_save(cid: str, body: dict = Body(...)):
    log = _log(cid)
    if not log["entries"]: raise HTTPException(400, "The log is empty.")
    log.update({"status": "saved", "saved_at": store.now(), "by": body.get("by") or "Nurse",
                "antiki": body.get("antiki"), "input_ml": int(body.get("input_ml") or 0), "output_ml": int(body.get("output_ml") or 0),
                "complications": body.get("complications") or "None", "doctor_note": body.get("doctor_note") or ""})
    return store.put("records", _renumber(log))

@app.post("/api/v/course/{cid}/log/reopen")
def v_log_reopen(cid: str):
    c = store.get("courses", cid)
    if c.get("grade"): raise HTTPException(400, "Already graded.")
    log = _log(cid); log["status"] = "open"; return store.put("records", log)

@app.post("/api/v/course/{cid}/meal_note")
def v_meal_note(cid: str, body: dict = Body(...)):
    """A personal note under one meal. The recipe stays the same for everyone (reviewer, 6 Dec)."""
    c = store.get("courses", cid)
    notes = c.setdefault("meal_notes", {})
    text = (body.get("text") or "").strip()[:300]
    if text: notes[str(int(body["n"]))] = text
    else: notes.pop(str(int(body["n"])), None)
    return store.put("courses", c)

@app.post("/api/v/course/{cid}/consent/{kind}/paper")
def v_consent_paper(cid: str, kind: str, body: dict = Body(...)):
    """Offline consent: a photo of the signed paper form."""
    if kind not in clinic.CONSENT_KINDS: raise HTTPException(400, "Unknown consent")
    if not body.get("photo"): raise HTTPException(400, "Add a photo of the signed form.")
    c = store.get("courses", cid)
    c.setdefault("consents", {})[kind] = {"signed": True, "via": "paper", "photo": body["photo"][:1_500_000], "at": store.now()}
    if kind == "vamana": c["vamana_consent"] = {"signed": True, "at": store.now()}
    return store.put("courses", c)

@app.post("/api/v/course/{cid}/consent/{kind}/countersign")
def v_consent_countersign(cid: str, kind: str):
    c = store.get("courses", cid)
    rec = (c.get("consents") or {}).get(kind)
    if not rec: raise HTTPException(400, "Not signed yet")
    rec["countersigned_by"] = c.get("vaidya"); rec["countersigned_at"] = store.now()
    return store.put("courses", c)

@app.get("/api/v/course/{cid}/consent/{kind}/image")
def v_consent_image(cid: str, kind: str):
    rec = (store.get("courses", cid).get("consents") or {}).get(kind) or {}
    return {"signature": rec.get("signature"), "photo": rec.get("photo")}

@app.post("/api/v/alerts/{aid}/resolve")
def v_resolve(aid: str):
    a = store.get("alerts", aid); a["resolved"] = store.now(); return store.put("alerts", a)

# ---------- Case paper: the hospital's Panchakarma long case history, filled in the app and accepted by the Vaidya.
def _course(cid):
    c = store.get("courses", cid)
    if not c: raise HTTPException(404, "Course not found")
    return c, store.get("patients", c["patient"])

@app.get("/api/v/course/{cid}/case")
def v_case(cid: str):
    return casepaper.view(*_course(cid))

@app.post("/api/v/course/{cid}/case")
def v_case_save(cid: str, body: dict = Body(...)):
    c, p = _course(cid)
    old = store.get("records", f"{cid}-case")
    if old and old.get("status") == "accepted": raise HTTPException(400, "This case paper is accepted. Reopen it to make changes.")
    doc = casepaper.clean(body, cid); doc["saved_at"] = store.now()
    store.put("records", doc)
    return casepaper.view(c, p)

@app.post("/api/v/course/{cid}/case/accept")
def v_case_accept(cid: str, body: dict = Body(default={})):
    """The Vaidya accepts the case paper. Saves the form sent with it, checks the must-have fields, then locks it."""
    c, p = _course(cid)
    old = store.get("records", f"{cid}-case")
    if old and old.get("status") == "accepted": raise HTTPException(400, "Already accepted.")
    form = body.get("paper") or casepaper.view(c, p)["paper"]
    doc = casepaper.merge(casepaper.clean(form, cid), casepaper.known(c, p))
    gaps = casepaper.missing(doc)
    if gaps: raise HTTPException(400, "Fill these before accepting: " + ", ".join(gaps) + ".")
    by = (body.get("by") or c.get("vaidya") or "Vaidya").strip()[:120]
    doc.update({"status": "accepted", "accepted_by": by, "accepted_at": store.now()})
    store.put("records", doc); store.log(cid, "case_paper_accepted", {"by": by})
    return casepaper.view(c, p)

@app.post("/api/v/course/{cid}/case/reopen")
def v_case_reopen(cid: str):
    c, p = _course(cid)
    doc = store.get("records", f"{cid}-case")
    if not doc or doc.get("status") != "accepted": raise HTTPException(400, "Not accepted yet.")
    doc["status"] = "draft"; doc["reopened_at"] = store.now(); doc.pop("accepted_at", None)
    store.put("records", doc); store.log(cid, "case_paper_reopened")
    return casepaper.view(c, p)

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
