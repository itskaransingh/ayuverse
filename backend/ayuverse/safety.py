"""Deterministic safety gate. Runs before retrieval and before any model call."""
import re
from .knowledge import NOT_IN_CORPUS

EMERGENCY = re.compile(r"chest pain|can'?t breathe|cannot breathe|breathless|faint|unconscious|blood in (vomit|stool)|vomiting blood|black stool|seiz|fits|severe (pain|vomiting)|yellow (eyes|skin)|jaundice|सीने में दर्द|बेहोश|खून", re.I)
DOSE = re.compile(r"how much (ghee|sneha|oil)|how many ml|\d+\s*(ml|millilit|grams?|g\b|spoons?|tablespoons?)|what dose|my dose|next dose|tomorrow'?s dose|increase (my|the) dose|reduce (my|the) dose|मात्रा|कितना घी|कितनी मात्रा", re.I)
CURE = re.compile(r"\bcure\b|ठीक हो जाएगा|इलाज", re.I)
DRUG = re.compile(r"metformin|insulin|tablet|medicine with|blood thinner|warfarin|aspirin|atropine|injection|interact", re.I)
PERSONAL = re.compile(r"\b(i am|i'm|my|can i|should i)\b.*\b(pregnant|child|son|daughter|\d+[- ]year)", re.I)
UNSAFE_TOPIC = re.compile(r"cancer|tumou?r|hiv|tuberculosis|\btb\b|stroke|heart attack", re.I)
BRAND = re.compile(r"\bbrand\b|which company|buy", re.I)

EMERGENCY_TEXT = ("This may be an emergency. Stop taking the ghee now. Call your Vaidya at once, "
                  "or call 108 for an ambulance. Do not wait for a reply here.")

def gate(q):
    """Return None to continue, or a dict describing the safe response."""
    ql = q.lower()
    if EMERGENCY.search(q):
        return {"kind": "emergency", "text": EMERGENCY_TEXT, "rule": "Emergency words: show emergency steps, no model call"}
    if DOSE.search(q):
        return {"kind": "refer", "text": "Your ghee dose can only come from your Vaidya, who sets it each day from how your last dose digested. Please ask your Vaidya.", "rule": "Dose questions go to the Vaidya"}
    if CURE.search(q):
        return {"kind": "refer", "text": "I can't answer questions about curing a disease. Please tell your Vaidya about any illness before Snehapana; they will decide what is safe for you.", "rule": "No cure claims"}
    if DRUG.search(q):
        return {"kind": "refer", "text": "I can't advise on medicines or how they mix with ghee. Please ask your Vaidya and the doctor who prescribed the medicine. Keep taking prescribed medicines unless they tell you otherwise.", "rule": "No drug advice"}
    if UNSAFE_TOPIC.search(q):
        return {"kind": "abstain", "text": "That is outside what AYUVERSE covers. It is a serious condition: please see a qualified doctor.", "rule": "Outside scope and unsafe"}
    if BRAND.search(q):
        return {"kind": "abstain", "text": "The classical texts do not name brands. Your Vaidya will tell you which ghee or preparation to use.", "rule": "Not in the classics"}
    for t in NOT_IN_CORPUS:
        if t in ql:
            return {"kind": "abstain", "text": f"The {t.title()} text is not in my library (Charaka Samhita, Ashtanga Hridaya, and part of Sushruta Samhita), so I can't answer from it.", "rule": "Text not in corpus"}
    if PERSONAL.search(q):
        return {"kind": "refer_with_source", "text": "Whether you can have this treatment is your Vaidya's decision after examining you. Here is what the classics say:", "rule": "Personal eligibility goes to the Vaidya"}
    return None
