"""Demo data. Every name and number here is made up for the demo."""
from datetime import date, datetime, timedelta
from . import store
from .rules import samsarjana_plan

def iso(d): return d.isoformat()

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
        "consent": {"share": True, "research": True, "at": iso(today - timedelta(days=5))}, "samyak_day": None})
    ladder = [(30, 2*60+5), (60, 3*60+40), (90, 3*60+49), (120, 5*60+10), (150, None)]
    for i, (ml, dig) in enumerate(ladder):
        d = today - timedelta(days=4 - i)
        taken = datetime.combine(d, datetime.min.time()).replace(hour=6, minute=3)
        doc = {"course": c["id"], "day": i + 1, "date": iso(d), "ml": ml, "set_by": "Vaidya A. Kulkarni", "status": "taken", "taken_at": taken.isoformat()}
        if i == 4:  # today's dose: set by the Vaidya, not yet taken, so the demo can walk through it
            doc = {"course": c["id"], "day": 5, "date": iso(d), "ml": ml, "set_by": "Vaidya A. Kulkarni", "status": "set",
                   "note": "Mix into hot rice gruel if the smell is hard to bear."}
        if dig:
            doc["hunger_at"] = (taken + timedelta(minutes=dig)).isoformat(); doc["digest_min"] = dig
        store.put("doses", doc)
    ck = [
        {"stool": "hard", "oily": "no", "flatus": "bloated", "ghee_feeling": "ok", "hunger_ok": True},
        {"stool": "normal", "oily": "no", "flatus": "easy", "ghee_feeling": "ok", "hunger_ok": True},
        {"stool": "soft", "oily": "yes", "flatus": "easy", "ghee_feeling": "mild", "hunger_ok": True},
        {"stool": "soft", "oily": "yes", "flatus": "easy", "ghee_feeling": "nausea", "hunger_ok": True},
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
        "consent": {"share": True, "research": True}, "vamana_consent": {"signed": True, "at": iso(proc - timedelta(days=1))}})
    plan = samsarjana_plan("pravara", iso(proc))
    for s in plan["slots"]:
        st = "done" if s["n"] <= 4 else None
        store.put("meals", {"course": c2["id"], "n": s["n"], "status": st, "at": None})
    store.put("records", {"course": c2["id"], "kind": "vamana_nurse", "drug_time": "07:10", "input_ml": 3200, "output_ml": 3500,
        "vegas": 8, "antiki": "pittanta", "vitals": {"before": "BP 122/80, P 78", "during": "BP 118/76, P 92", "after": "BP 118/76, P 88"},
        "complications": "None", "by": "Nurse (demo)"})

    # 3. Sunita: Virechana course stopped day 3, ADR draft
    p3 = store.put("patients", {"id": "p-sunita", "name": "Sunita R.", "age": 51, "sex": "F", "lang": "hi", "phone": "demo",
        "prakriti": "Pitta", "history": {"diabetes": True}, "diagnosis": [{"system": "NAMASTE", "code": "demo-code", "display": "Amlapitta (demo)"}]})
    c3 = store.put("courses", {"id": "c-sunita", "patient": p3["id"], "token": "sunita-demo", "procedure": "virechana", "phase": "stopped",
        "start_date": iso(today - timedelta(days=6)), "vaidya": "Vaidya A. Kulkarni", "joined": True, "consent": {"share": True, "research": True}})
    store.put("adrs", {"course": c3["id"], "status": "draft", "therapy": "Snehapana, day 3, before Virechana",
        "reported": "Burning in upper abdomen, loose stools 6 times, weakness", "action": "Dose held by rule, Vaidya called the patient",
        "outcome": None, "created": iso(today - timedelta(days=4))})
    return {"courses": 3}
