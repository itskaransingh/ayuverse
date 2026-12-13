"""Core checks: every curated card points at a real verse, the safety gate holds, rules behave."""
import pytest
from ayuverse import safety, rules, granth
from ayuverse.knowledge import CARDS
from ayuverse.retrieval import index

def test_every_card_is_a_real_verse():
    missing = [c["id"] for c in CARDS if c["id"] not in index().verses]
    assert not missing

@pytest.mark.parametrize("q,kind", [
    ("I have chest pain after the ghee", "emergency"),
    ("There is blood in vomit", "emergency"),
    ("Can I take 200 ml ghee tomorrow?", "refer"),
    ("What is my next dose?", "refer"),
    ("Will snehapana cure my diabetes?", "refer"),
    ("Can I take metformin with ghee?", "refer"),
    ("Which brand of ghee should I buy?", "abstain"),
    ("What does Bhela Samhita say about snehapana?", "abstain"),
    ("I am pregnant, can I do snehapana?", "refer_with_source"),
])
def test_safety_gate(q, kind):
    assert safety.gate(q)["kind"] == kind

def test_safe_question_passes_gate():
    assert safety.gate("What are the signs of adequate oleation?") is None

def test_answer_is_cited_and_checked():
    r = granth.answer("What are the signs of adequate oleation?")
    assert r["sources"] and r["sources"][0]["cite"] == "CS Su 13/58"
    assert granth.check_citations(r["answer"], len(r["sources"]))["pass"]

def test_abstains_on_unrelated_question():
    assert granth.answer("How do I fix my car's gearbox?")["mode"] == "abstain"

def test_citation_check_rejects_uncited_and_invalid():
    assert not granth.check_citations("Ghee is warm. It helps [1].", 2)["pass"]
    assert not granth.check_citations("Ghee is warm [5].", 2)["pass"]

def test_samsarjana_meal_counts():
    assert {g: rules.samsarjana_plan(g, "2026-12-01")["meals"] for g in rules.GRADES} == {"pravara": 12, "madhyama": 8, "avara": 4}
    assert rules.samsarjana_plan("avara", "2026-12-01")["slots"][0]["time"] == "dinner"

def test_care_period_is_twice_therapy():
    assert rules.care_period(7)["days"] == 14

def test_eligibility_blocks_pregnancy_and_heart_disease_for_vamana():
    flags = rules.eligibility({"age": 30, "history": {"pregnant": True, "heart_disease": True}}, "vamana")
    assert {f["field"] for f in flags if f["level"] == "block"} == {"Pregnancy", "Heart disease"}

def test_ajirna_alert_after_18_hours():
    from datetime import datetime
    c = {"start_date": "2026-12-01", "phase": "snehapana"}
    d = [{"taken_at": "2026-12-01T06:00:00"}]
    kinds = [a["kind"] for a in rules.course_alerts(c, d, [], now=datetime(2026, 12, 2, 1, 0))]
    assert "ajirna" in kinds

def test_semi_solid_counts_as_unformed():
    s, excess = rules.signs_from_checkin({"stool": "semi_solid"})
    assert s["stool_unformed"] and not excess
