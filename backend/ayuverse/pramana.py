"""Pramana: coded course records, FHIR export and adverse-reaction drafts.
Records leave the clinic only with the patient's research consent."""
from datetime import datetime
from . import store

def course_record(course, patient, anonymise=True):
    doses = sorted(store.where("doses", course["id"]), key=lambda d: d["day"])
    return {"patient": f"#{course['id'][-6:]}" if anonymise else patient["name"],
            "age": patient.get("age"), "sex": patient.get("sex"), "diagnosis": patient.get("diagnosis", []),
            "procedure": course["procedure"], "phase": course["phase"], "samyak_day": course.get("samyak_day"),
            "grade": course.get("grade"), "doses": [{"day": d["day"], "ml": d["ml"], "digest_min": d.get("digest_min")} for d in doses],
            "research_consent": bool(course.get("consent", {}).get("research"))}

def fhir_bundle(course, patient):
    """A minimal FHIR R4 collection bundle: Patient (anonymised), Condition, Procedure, MedicationAdministration."""
    pid = f"anon-{course['id'][-6:]}"
    entries = [{"resource": {"resourceType": "Patient", "id": pid, "gender": {"M": "male", "F": "female"}.get(patient.get("sex"), "unknown")}}]
    for i, dx in enumerate(patient.get("diagnosis", [])):
        entries.append({"resource": {"resourceType": "Condition", "id": f"{pid}-dx{i}", "subject": {"reference": f"Patient/{pid}"},
            "code": {"coding": [{"system": "http://namstp.ayush.gov.in" if dx["system"] == "NAMASTE" else "http://id.who.int/icd/release/11/mms",
                                 "code": dx["code"], "display": dx["display"]}]}}})
    entries.append({"resource": {"resourceType": "Procedure", "id": f"{pid}-proc", "status": "completed" if course.get("grade") else "in-progress",
        "subject": {"reference": f"Patient/{pid}"}, "code": {"text": course["procedure"].title()},
        "outcome": {"text": f"Shuddhi: {course['grade']}" if course.get("grade") else "pending"}}})
    for d in sorted(store.where("doses", course["id"]), key=lambda d: d["day"]):
        entries.append({"resource": {"resourceType": "MedicationAdministration", "id": f"{pid}-sneha-{d['day']}", "status": "completed",
            "subject": {"reference": f"Patient/{pid}"}, "medicationCodeableConcept": {"text": course.get("ghee", "ghrita")},
            "effectiveDateTime": d.get("taken_at"), "dosage": {"dose": {"value": d["ml"], "unit": "mL"}, "route": {"text": "oral"}},
            "note": [{"text": f"Digestion time {d.get('digest_min')} min"}] if d.get("digest_min") else []}})
    return {"resourceType": "Bundle", "type": "collection", "timestamp": datetime.now().isoformat(), "entry": entries}

def summary():
    courses = store.where("courses")
    doses = [d for c in courses for d in store.where("doses", c["id"])]
    on_time = [d for d in doses if d.get("taken_at") and d["taken_at"][11:13] in ("05", "06", "07")]
    samyak = sorted(c["samyak_day"] for c in courses if c.get("samyak_day"))
    rows = []
    for c in courses:
        p = store.get("patients", c["patient"])
        rows.append({**course_record(c, p), "course_id": c["id"], "adr": bool(store.where("adrs", c["id"]))})
    return {"courses": len(courses), "doses": len(doses), "on_time_pct": round(100 * len(on_time) / len(doses)) if doses else None,
            "median_samyak_day": samyak[len(samyak)//2] if samyak else None,
            "repeated": 0, "rows": rows, "adrs": [a for c in courses for a in store.where("adrs", c["id"])]}
