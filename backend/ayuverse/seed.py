"""Demo data. Every name and number here is made up for the demo."""
from datetime import date, datetime, timedelta
from . import store
from .rules import samsarjana_plan

def iso(d): return d.isoformat()

# A drawn squiggle standing in for a finger signature in the demo.
SIGN = "data:image/svg+xml;utf8," + "<svg xmlns='http://www.w3.org/2000/svg' width='240' height='80'><path d='M10 55 C 30 10, 45 70, 60 40 S 90 20, 105 50 S 140 60, 150 30 S 190 45, 230 35' fill='none' stroke='%23111' stroke-width='3'/></svg>"

def signed(name, at, lang="en"):
    return {"signed": True, "via": "app", "name": name, "mobile": "demo", "lang": lang, "read_mode": "self", "media": False,
            "clauses": ["no_guarantee", "not_safe", "extra"], "at": at, "signature": SIGN}

def seed():
    store.reset()
    today = date.today(); nowdt = datetime.now().replace(second=0, microsecond=0)
    # 1. Ramesh: Snehapana day 5 before Vamana
    p = store.put("patients", {"id": "p-ramesh", "name": "Ramesh M.", "age": 42, "sex": "M", "lang": "en", "phone": "demo",
        "prakriti": "Kapha-Pitta", "desha": "Sadharana", "ritu": "Hemanta (early winter)", "koshtha": "krura",
        "history": {"diabetes": False, "hypertension": False, "heart_disease": False, "pregnant": False},
        "diagnosis": [{"system": "NAMASTE", "code": "demo-code", "display": "Kushtha (skin disorder)"},
                      {"system": "ICD-11 TM2", "code": "demo-code", "display": "TM2 pattern (demo)"}]})
    c = store.put("courses", {"id": "c-ramesh", "patient": p["id"], "token": "ramesh-demo", "procedure": "vamana",
        "phase": "snehapana", "start_date": iso(today - timedelta(days=4)), "ghee": "plain cow ghee",
        "vaidya": "Vaidya A. Kulkarni", "clinic": "Shanti Ayurveda Clinic (demo)", "joined": True,
        "consent": {"share": True, "research": True, "at": iso(today - timedelta(days=5))}, "samyak_day": None,
        "consents": {"snehapana": signed("Ramesh M.", iso(today - timedelta(days=5)) + "T18:20:00")}})
    ladder = [(30, 2*60+5), (60, 3*60+40), (90, 3*60+49), (120, 5*60+10), (150, None)]
    for i, (ml, dig) in enumerate(ladder):
        d = today - timedelta(days=4 - i)
        taken = datetime.combine(d, datetime.min.time()).replace(hour=6, minute=3)
        doc = {"course": c["id"], "day": i + 1, "date": iso(d), "ml": ml, "set_by": "Vaidya A. Kulkarni", "status": "taken", "taken_at": taken.isoformat()}
        if i == 4:  # today's dose: set by the Vaidya, not yet taken, so the demo can walk through it
            doc = {"course": c["id"], "day": 5, "date": iso(d), "ml": ml, "set_by": "Vaidya A. Kulkarni", "status": "set",
                   "note": "Mix into hot rice gruel if the smell is hard to bear."}
        if dig:
            doc["hunger_at"] = (taken + timedelta(minutes=dig)).isoformat(); doc["digest_min"] = doc["hunger_min"] = dig
            doc["stool_morning"] = True; doc["dinner_digested"] = True
            doc["ate_between"] = {"value": i == 2, "what": "Half a cup of tea at the office" if i == 2 else ""}
        store.put("doses", doc)
    ck = [
        {"stool": "hard", "oily": "no", "flatus": "bloated", "ghee_feeling": "ok", "sleep": "sound", "hunger_ok": True},
        {"stool": "normal", "oily": "no", "flatus": "easy", "ghee_feeling": "ok", "sleep": "sound", "hunger_ok": True},
        {"stool": "soft", "oily": "yes", "flatus": "easy", "ghee_feeling": "mild", "sleep": "interrupted", "hunger_ok": True},
        {"stool": "semi_solid", "oily": "yes", "flatus": "easy", "ghee_feeling": "nausea", "sleep": "sound", "hunger_ok": True},
    ]
    for i, a in enumerate(ck):
        store.put("checkins", {"course": c["id"], "day": i + 1, "answers": a, "at": iso(today - timedelta(days=4 - i)) + "T19:02:00"})
    store.put("messages", {"course": c["id"], "from": "patient", "text": "I can't drink it today. Even the smell makes me want to vomit.", "at": (nowdt - timedelta(hours=3)).isoformat()})
    store.put("messages", {"course": c["id"], "from": "vaidya", "text": "Ramesh ji, this is expected now. Mix today's 150 ml of ghee into hot rice gruel and eat it slowly. Tell me if the nausea continues.", "at": (nowdt - timedelta(hours=2, minutes=40)).isoformat()})

    # 2. Anil: after Vamana, Samsarjana day 3
    p2 = store.put("patients", {"id": "p-anil", "name": "Anil K.", "age": 36, "sex": "M", "lang": "hi", "phone": "demo",
        "prakriti": "Kapha", "desha": "Anupa", "ritu": "Hemanta", "koshtha": "madhyama", "history": {},
        "diagnosis": [{"system": "NAMASTE", "code": "demo-code", "display": "Tamaka shvasa (demo)"}]})
    proc = today - timedelta(days=2)
    c2 = store.put("courses", {"id": "c-anil", "patient": p2["id"], "token": "anil-demo", "procedure": "vamana", "phase": "samsarjana",
        "start_date": iso(proc - timedelta(days=8)), "samyak_day": 6, "procedure_date": iso(proc), "grade": "pravara",
        "vaidya": "Vaidya A. Kulkarni", "clinic": "Shanti Ayurveda Clinic (demo)", "joined": True, "therapy_days": 7,
        "consent": {"share": True, "research": True}, "vamana_consent": {"signed": True, "at": iso(proc - timedelta(days=1))},
        "consents": {"snehapana": signed("Anil K.", iso(proc - timedelta(days=9)) + "T17:40:00", "hi"),
                     "vamana": {**signed("Anil K.", iso(proc - timedelta(days=1)) + "T18:05:00", "hi"), "countersigned_by": "Vaidya A. Kulkarni",
                                "countersigned_at": iso(proc - timedelta(days=1)) + "T18:30:00"}},
        "meal_notes": {"5": "Add a little grated bottle gourd (lauki) to the vilepi."}})
    plan = samsarjana_plan("pravara", iso(proc))
    for s in plan["slots"]:
        st = "done" if s["n"] <= 4 else None
        store.put("meals", {"course": c2["id"], "n": s["n"], "status": st, "at": None})
    E = lambda t, ty, **k: {"type": ty, "time": t, "at": iso(proc) + "T" + t + ":00", **k}
    vt = ["aushadha", "kapha", "kapha", "kapha", "kapha_pitta", "kapha_pitta", "pitta", "pitta"]
    vtimes = ["07:22", "07:26", "07:31", "07:37", "07:44", "07:52", "08:01", "08:12"]
    entries = [E("06:55", "bp", sys="122", dia="80", pulse="78"), E("07:00", "drug", name="Akantha pana: milk", qty="1.5 L"),
               E("07:10", "drug", name="Madanaphala yoga (demo)", qty="as prescribed"), E("07:20", "start")]
    entries += [E(t, "vega", vtype=v) for t, v in zip(vtimes, vt)]
    entries += [E("07:35", "bp", sys="118", dia="76", pulse="92"), E("08:05", "bp", sys="116", dia="76", pulse="90"),
                E("08:20", "end"), E("08:35", "bp", sys="118", dia="76", pulse="88")]
    entries.sort(key=lambda e: e["time"])
    n = 0
    for e in entries:
        if e["type"] == "vega": n += 1; e["n"] = n
    store.put("records", {"id": f"{c2['id']}-log", "course": c2["id"], "kind": "procedure_log", "status": "saved", "entries": entries, "vegas": n,
        "antiki": "Pittanta", "input_ml": 3200, "output_ml": 3500, "complications": "None", "by": "Nurse (demo)",
        "doctor_note": "Mild giddiness after vega 7, settled with rest. Pulse steady.", "saved_at": iso(proc) + "T08:40:00"})

    # 3. Sunita: Virechana course stopped day 3, ADR draft
    p3 = store.put("patients", {"id": "p-sunita", "name": "Sunita R.", "age": 51, "sex": "F", "lang": "hi", "phone": "demo",
        "prakriti": "Pitta", "history": {"diabetes": True}, "diagnosis": [{"system": "NAMASTE", "code": "demo-code", "display": "Amlapitta (demo)"}]})
    c3 = store.put("courses", {"id": "c-sunita", "patient": p3["id"], "token": "sunita-demo", "procedure": "virechana", "phase": "stopped",
        "start_date": iso(today - timedelta(days=6)), "vaidya": "Vaidya A. Kulkarni", "joined": True, "consent": {"share": True, "research": True},
        "consents": {"snehapana": signed("Sunita R.", iso(today - timedelta(days=7)) + "T11:00:00", "hi")}})
    store.put("adrs", {"course": c3["id"], "status": "draft", "therapy": "Snehapana, day 3, before Virechana",
        "reported": "Burning in upper abdomen, loose stools 6 times, weakness", "action": "Dose held by rule, Vaidya called the patient",
        "outcome": None, "created": iso(today - timedelta(days=4))})
    # 4. Meera: new patient, has not joined yet. Shows About Panchakarma and the first consent.
    p4 = store.put("patients", {"id": "p-meera", "name": "Meera S.", "age": 34, "sex": "F", "lang": "en", "phone": "demo",
        "prakriti": "Pitta-Kapha", "desha": "Sadharana", "ritu": "Hemanta", "koshtha": "madhyama", "history": {},
        "diagnosis": [{"system": "NAMASTE", "code": "demo-code", "display": "Ekakushtha (psoriasis, demo)"}]})
    store.put("courses", {"id": "c-meera", "patient": p4["id"], "token": "meera-demo", "procedure": "vamana", "phase": "snehapana",
        "start_date": iso(today), "ghee": "plain cow ghee", "vaidya": "Vaidya A. Kulkarni", "clinic": "Shanti Ayurveda Clinic (demo)",
        "joined": False, "samyak_day": None})
    return {"courses": 4}
