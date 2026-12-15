"""Deterministic clinical rules. Every rule names its source. The AI never sets a dose."""
from datetime import date, datetime, timedelta
from .clinic import ASSUMPTIONS

# ---- Eligibility: shown to the Vaidya as a checklist. Never auto-clears a patient.
HISTORY_FIELDS = [
    ("pregnant", "Pregnancy", "block", "Ca.1.13.54", "Pregnant women are not oleated; Panchakarma is not done in pregnancy."),
    ("heart_disease", "Heart disease", "block", "Ca.8.2.8", "Heart disease is a contraindication for vamana. Sudden BP change can cause shock."),
    ("diabetes", "Diabetes", "caution", "Ca.1.13.53", "Watch sugar levels while the diet changes; co-manage with the physician."),
    ("hypertension", "Hypertension", "caution", "Ca.8.2.8", "Monitor BP closely on vamana day."),
    ("dyslipidaemia", "Dyslipidaemia", "caution", "Ca.1.13.53", "Greatly increased kapha and meda: dry first, then oleate."),
    ("obesity", "Obesity", "caution", "Ca.1.13.53", "Greatly increased kapha and meda: dry first, then oleate."),
    ("weak_digestion", "Constantly weak digestion", "block", "Ca.1.13.54", "Not to be oleated."),
]

def eligibility(patient, procedure):
    h = patient.get("history", {})
    out = []
    for key, label, level, src, why in HISTORY_FIELDS:
        if h.get(key):
            if key == "heart_disease" and procedure != "vamana": level = "caution"
            out.append({"field": label, "level": level, "source": src, "why": why})
    age = patient.get("age") or 0
    if age and (age < 16 or age > 70):
        out.append({"field": f"Age {age}", "level": "block" if procedure == "vamana" else "caution", "source": "Ca.8.2.8",
                    "why": "Children and the elderly are listed as not fit for emesis."})
    return out

# ---- Readiness signs (CS Su 13/57-59). Patient-reportable ones come from the evening check-in.
SIGNS = [
    {"key": "flatus", "label": "Flatus passes downward easily", "sanskrit": "वातानुलोम्य", "source": "Ca.1.13.58", "who": "patient"},
    {"key": "hunger", "label": "Strong hunger after the dose", "sanskrit": "दीप्ताग्नि", "source": "Ca.1.13.58", "who": "patient"},
    {"key": "stool_oily", "label": "Oily stool", "sanskrit": "स्निग्ध वर्चस्", "source": "Ca.1.13.58", "who": "patient"},
    {"key": "stool_unformed", "label": "Soft, unformed stool", "sanskrit": "असंहत वर्चस्", "source": "Ca.1.13.58", "who": "patient"},
    {"key": "aversion", "label": "Aversion to ghee", "sanskrit": "स्नेहोद्वेग", "source": "Ah.1.16.31", "who": "patient"},
    {"key": "softness", "label": "Softness and unctuousness of the body", "sanskrit": "मार्दवं स्निग्धता चाङ्गे", "source": "Ca.1.13.58", "who": "vaidya"},
]

def signs_from_checkin(ans):
    """Map one evening check-in to the signs it shows."""
    s = {}
    unformed = ("soft", "watery", "semi_solid") if ASSUMPTIONS["semi_solid_is_unformed"] else ("soft", "watery")
    s["stool_unformed"] = ans.get("stool") in unformed
    s["stool_oily"] = ans.get("oily") == "yes"
    s["flatus"] = ans.get("flatus") == "easy"
    s["aversion"] = ans.get("ghee_feeling") in ("mild", "nausea", "vomit")
    s["hunger"] = bool(ans.get("hunger_ok"))
    excess = ans.get("ghee_feeling") == "vomit" or ans.get("stool") == "watery"
    return s, excess

# ---- Alerts. (kind, who sees it, severity, text, source)
def course_alerts(course, doses, checkins, now=None):
    now = now or datetime.now()
    alerts = []
    day = course_day(course, now.date())
    if course.get("phase") == "snehapana" and day > 7 and not course.get("samyak_day"):
        alerts.append({"kind": "day7", "audience": "vaidya", "severity": "high",
                       "text": f"Day {day} without samyak snigdha. Stop scheduling doses and re-plan.",
                       "source": "Ca.1.13.51"})
    last = doses[-1] if doses else None
    if last and last.get("taken_at") and not last.get("hunger_at"):
        taken = datetime.fromisoformat(last["taken_at"])
        if now - taken > timedelta(hours=18):
            alerts.append({"kind": "ajirna", "audience": "both", "severity": "high",
                           "text": "Yesterday's ghee is not yet digested. Next dose is on hold: the patient is asked to visit the Vaidya.",
                           "source": "Ca.1.13.61"})
    if last and last.get("date") == now.date().isoformat() and last.get("stool_morning") is False and not last.get("taken_at"):
        alerts.append({"kind": "no_stool", "audience": "vaidya", "severity": "medium",
                       "text": "No stool passed this morning. The patient is waiting before today's ghee.", "source": None})
    for c in checkins[-1:]:
        a = c["answers"]
        if a.get("ghee_feeling") == "vomit":
            alerts.append({"kind": "vomit", "audience": "vaidya", "severity": "high",
                           "text": "Patient reported vomiting on seeing or smelling ghee.", "source": "Ca.1.13.59"})
        elif a.get("ghee_feeling") == "nausea":
            alerts.append({"kind": "aversion", "audience": "vaidya", "severity": "medium",
                           "text": "Nausea at the sight of ghee: a sign of oleation, or of excess. Review before tomorrow's dose.",
                           "source": "Ah.1.16.31"})
        if ASSUMPTIONS["poor_sleep_alerts"] and a.get("sleep") in ("interrupted", "difficult"):
            alerts.append({"kind": "sleep", "audience": "vaidya", "severity": "medium", "text": "Poor sleep reported.", "source": None})
        if a.get("stool") == "watery":
            alerts.append({"kind": "loose", "audience": "vaidya", "severity": "medium",
                           "text": "Watery stools reported. Check for excess oleation.", "source": "Ca.1.13.59"})
    return alerts

def course_day(course, today=None):
    today = today or date.today()
    return (today - date.fromisoformat(course["start_date"])).days + 1

# ---- Red flags the patient can raise from home ("I feel unwell")
RED_FLAGS = [
    {"key": "chest", "label": "Chest pain or breathlessness", "action": "emergency"},
    {"key": "faint", "label": "Fainting or confusion", "action": "emergency"},
    {"key": "blood", "label": "Blood in vomit or stool", "action": "emergency"},
    {"key": "yellow", "label": "Yellow eyes or skin", "action": "urgent"},
    {"key": "pain", "label": "Severe stomach pain or burning", "action": "urgent"},
    {"key": "vomit", "label": "Vomiting", "action": "urgent"},
    {"key": "fever", "label": "Fever", "action": "urgent"},
    {"key": "other", "label": "Something else", "action": "message"},
]

# ---- Samsarjana krama. Item order by grade, CS Si 1/11 and AH Su 18/29.
# Meal counts per item follow the common teaching reading [M]; the clinical lead confirms.
GRADES = {
    "pravara": {"label": "Pravara (superior)", "days": 7, "plan": [("peya", 3), ("vilepi", 3), ("akrita_yusha", 1), ("krita_yusha", 2), ("akrita_rasa", 1), ("krita_rasa", 2)]},
    "madhyama": {"label": "Madhyama (medium)", "days": 5, "plan": [("peya", 2), ("vilepi", 2), ("akrita_yusha", 1), ("krita_yusha", 1), ("akrita_rasa", 1), ("krita_rasa", 1)]},
    "avara": {"label": "Avara (minor)", "days": 3, "plan": [("peya", 1), ("vilepi", 1), ("krita_yusha", 1), ("krita_rasa", 1)]},
}

FOODS = {
    "peya": {"en": "Peya", "hi": "पेया", "local": "thin rice kanji (rice water with a few grains)",
             "recipe": ["Wash 1 tablespoon of rice.", "Boil in about 14 tablespoons of water until the grains are very soft.", "Serve warm, mostly liquid, with a pinch of rock salt only if your Vaidya allows."]},
    "vilepi": {"en": "Vilepi", "hi": "विलेपी", "local": "thick rice gruel, like a soft khichdi without dal",
               "recipe": ["Wash 1 part rice.", "Cook in about 4 parts water until soft and thick.", "Eat warm, only when hungry."]},
    "akrita_yusha": {"en": "Akrita yusha", "hi": "अकृत यूष", "local": "plain moong dal water, no salt or tadka",
                     "recipe": ["Boil 1 part split moong dal in about 18 parts water until it breaks down.", "Strain the soup.", "Drink warm. No salt, no spices."]},
    "krita_yusha": {"en": "Krita yusha", "hi": "कृत यूष", "local": "moong dal soup with a light tadka",
                    "recipe": ["Make the moong soup as above.", "Add a little ghee tadka with cumin and a pinch of ginger and rock salt.", "Eat warm with a little soft rice if your Vaidya allows."]},
    "akrita_rasa": {"en": "Akrita rasa", "hi": "अकृत रस", "local": "plain meat soup, or a vegetable soup substitute",
                    "recipe": ["Classically a light meat soup without seasoning.", "Vegetarian substitute (your Vaidya confirms): a thin soup of bottle gourd or moong, unseasoned."]},
    "krita_rasa": {"en": "Krita rasa", "hi": "कृत रस", "local": "seasoned meat soup, or a seasoned vegetable soup",
                   "recipe": ["The same soup with a light ghee tadka, ginger and rock salt.", "Then move to your normal diet when your Vaidya says."]},
}

def samsarjana_plan(grade, procedure_day):
    """Meal slots, two a day (lunch, dinner), numbered by meal not by day (reviewer, 6 Dec).
    The first meal is the procedure day's dinner or lunch: ASSUMPTIONS["first_meal"]."""
    g = GRADES[grade]
    items = [it for it, n in g["plan"] for _ in range(n)]
    start = date.fromisoformat(procedure_day)
    offset = 1 if ASSUMPTIONS["first_meal"] == "dinner" else 0
    slots = []
    for i, it in enumerate(items):
        k = i + offset  # even k = lunch, odd k = dinner; k // 2 = days after the procedure
        slots.append({"n": i + 1, "date": (start + timedelta(days=k // 2)).isoformat(),
                      "time": "dinner" if k % 2 else "lunch", "item": it, **FOODS[it]})
    return {"grade": grade, "label": g["label"], "meals": len(items), "slots": slots,
            "sources": ["Ca.8.1.11", "Ah.1.18.29"], "note": "Meal counts per item: common teaching reading [M], confirmed by the Vaidya."}

def care_period(therapy_days):
    """Parihara: twice the time the therapy took (CS Si 1/54)."""
    return {"days": 2 * therapy_days, "source": "Ca.8.1.54"}

# ---- Patient advice (Harsha: these go to the patient as advice, with a positive alternative)
ADVICE = {
    "do": [
        {"text": "Use warm water for drinking and washing.", "source": "Ca.1.13.62"},
        {"text": "Sleep only at night.", "source": "Ca.1.13.62"},
        {"text": "Don't hold back stool, urine, gas or burps.", "source": "Ca.1.13.62"},
        {"text": "Keep celibacy during the course.", "source": "Ca.1.13.62"},
        {"text": "Use a comfortable bed and seat, out of the wind.", "source": "Ca.1.13.63"},
    ],
    "avoid": [
        {"text": "Exercise and heavy work", "instead": "Rest; a slow short walk at home is fine", "source": "Ca.1.13.63"},
        {"text": "Loud talking", "instead": "Speak softly and less", "source": "Ca.1.13.63"},
        {"text": "Anger and grief", "instead": "Try quiet breathing, meditation or gentle yoga nidra", "source": "Ca.1.13.63"},
        {"text": "Cold, sun and wind", "instead": "Stay indoors, cover up, use warm water", "source": "Ca.1.13.63"},
        {"text": "Travel, riding, long walks", "instead": "Plan to stay home these days", "source": "Ah.1.16.27"},
        {"text": "Day sleep, smoke and dust", "instead": "Short rest lying down without sleeping", "source": "Ah.1.16.27"},
        {"text": "Oily food on top of the ghee", "instead": "Only the light warm food your plan shows", "source": "Ca.1.13.64"},
    ],
}
