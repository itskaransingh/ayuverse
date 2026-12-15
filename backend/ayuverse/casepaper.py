"""Panchakarma long case history and examination record (the hospital's two-page case paper).

One case paper per course, stored in `records` as `{course}-case`. While it is a draft, empty fields
are filled from what the app already knows (patient, doses, procedure log, grade). The Vaidya accepts
it, which locks it; reopening is allowed until the course is discharged.
"""
from datetime import datetime
from . import store, rules

SECTIONS = {
    "header": ["reg_no", "opd_ipd_no", "admission_date", "discharge_date", "bed_no"],
    "demographics": ["name", "age", "sex", "contact", "address", "occupation", "chief_complaints", "history",
                     "prakriti", "agni", "koshtha"],
    "pariksha": ["nadi", "mala", "mutra", "jihva", "shabda", "sparsha", "drik", "akriti"],
    "pradhana": ["date", "akantha_pana", "yoga", "dose", "vegas", "upavegas", "antiki", "input_ml", "output_ml",
                 "quality", "shuddhi", "complications"],
    "discharge": ["pathya", "apathya", "follow_up", "medicines"],
}
PURVA_DAYS = 7
PURVA_FIELDS = ["date", "medicine", "dose_ml", "time", "jeerna", "swedana", "sign"]
CHOICES = {"sex": ["M", "F", "Other"], "agni": ["Mandagni", "Tikshnagni", "Vishamagni", "Samagni"],
           "koshtha": ["Krura", "Mridu", "Madhyama"], "antiki": ["Kaphanta", "Pittanta", "Vatanta"],
           "shuddhi": ["pravara", "madhyama", "avara"]}

def _id(cid): return f"{cid}-case"

def blank(cid):
    return {"id": _id(cid), "course": cid, "kind": "case_paper", "status": "draft",
            **{s: {f: "" for f in fs} for s, fs in SECTIONS.items()},
            "purva": [{"day": i + 1, **{f: "" for f in PURVA_FIELDS}} for i in range(PURVA_DAYS)],
            "diet_remarks": {}}

def _hm(iso):
    try: return datetime.fromisoformat(iso).strftime("%H:%M")
    except (TypeError, ValueError): return ""

def known(c, p):
    """What the app already recorded, laid out like the case paper."""
    k = blank(c["id"])
    k["header"]["admission_date"] = c.get("start_date", "")
    sex = {"M": "M", "F": "F"}.get(p.get("sex"), "Other" if p.get("sex") else "")
    k["demographics"].update({"name": p.get("name", ""), "age": str(p.get("age") or ""), "sex": sex,
                              "contact": "" if p.get("phone") == "demo" else p.get("phone", ""),
                              "chief_complaints": "; ".join(d["display"] for d in p.get("diagnosis") or []),
                              "prakriti": p.get("prakriti", ""), "koshtha": (p.get("koshtha") or "").capitalize()})
    ghee = c.get("ghee", "")
    for d in sorted(store.where("doses", c["id"]), key=lambda d: d["day"]):
        if not 1 <= d["day"] <= PURVA_DAYS: continue
        row = k["purva"][d["day"] - 1]
        row.update({"date": d.get("date", ""), "medicine": ghee, "dose_ml": str(d.get("ml") or ""), "time": _hm(d.get("taken_at")),
                    "jeerna": f"{d['digest_min'] / 60:.1f} h" if d.get("digest_min") else "", "sign": d.get("set_by", "")})
    log = store.get("records", f"{c['id']}-log")
    if log and log.get("status") == "saved":
        drugs = [e for e in log["entries"] if e["type"] == "drug"]
        akantha = next((e for e in drugs if "akantha" in (e.get("name") or "").lower()), None)
        yoga = next((e for e in drugs if e is not akantha), None)
        k["pradhana"].update({"date": c.get("procedure_date") or (log.get("saved_at") or "")[:10],
                              "akantha_pana": f"{akantha['name'].split(':')[-1].strip()} {akantha.get('qty', '')}".strip() if akantha else "",
                              "yoga": yoga.get("name", "") if yoga else "", "dose": yoga.get("qty", "") if yoga else "",
                              "vegas": str(log.get("vegas") or ""), "antiki": log.get("antiki") or "",
                              "input_ml": str(log.get("input_ml") or ""), "output_ml": str(log.get("output_ml") or ""),
                              "complications": log.get("complications") or ""})
    if c.get("grade"): k["pradhana"]["shuddhi"] = c["grade"]
    return k

def merge(saved, k):
    """Saved values win; empty saved fields take what the app knows."""
    out = {**k, **{x: saved[x] for x in saved if x not in SECTIONS and x not in ("purva",)}}
    for s in SECTIONS:
        out[s] = {f: (saved.get(s, {}).get(f) or k[s][f]) for f in SECTIONS[s]}
    rows = saved.get("purva") or []
    out["purva"] = [{f: ((rows[i].get(f) if i < len(rows) else "") or k["purva"][i][f]) for f in ["day", *PURVA_FIELDS]} for i in range(PURVA_DAYS)]
    return out

def diet(grade, day):
    if not day: day = datetime.now().date().isoformat()
    return {g: rules.samsarjana_plan(g, day) for g in rules.GRADES} | {"selected": grade or None}

def view(c, p):
    saved = store.get("records", _id(c["id"]))
    doc = saved if saved and saved.get("status") == "accepted" else merge(saved or {}, known(c, p))
    grade = doc["pradhana"].get("shuddhi") or c.get("grade")
    return {"paper": doc, "diet": diet(grade, doc["pradhana"].get("date") or c.get("procedure_date")),
            "choices": CHOICES, "clinic": c.get("clinic") or "", "vaidya": c.get("vaidya") or ""}

def clean(body, cid):
    """Keep only known fields, as short strings."""
    doc = blank(cid)
    for s, fs in SECTIONS.items():
        src = body.get(s) or {}
        for f in fs: doc[s][f] = str(src.get(f) or "")[:2000]
    rows = body.get("purva") or []
    for i in range(min(len(rows), PURVA_DAYS)):
        for f in PURVA_FIELDS: doc["purva"][i][f] = str(rows[i].get(f) or "")[:200]
    doc["diet_remarks"] = {str(k): str(v)[:200] for k, v in (body.get("diet_remarks") or {}).items() if v}
    if doc["pradhana"]["shuddhi"] and doc["pradhana"]["shuddhi"] not in rules.GRADES: doc["pradhana"]["shuddhi"] = ""
    return doc

# Fields that must be filled before the Vaidya can accept the paper.
REQUIRED = [("demographics", "name", "Patient name"), ("demographics", "age", "Age"), ("demographics", "sex", "Sex"),
            ("demographics", "chief_complaints", "Chief complaints"), ("demographics", "prakriti", "Prakriti"),
            ("demographics", "koshtha", "Koshtha")]

def missing(doc):
    return [label for s, f, label in REQUIRED if not (doc.get(s) or {}).get(f, "").strip()]
