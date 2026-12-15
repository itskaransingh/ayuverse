from fastapi.testclient import TestClient
from ayuverse.api import app

def test_demo_flow():
    with TestClient(app) as c:
        c.post("/api/demo/reset")
        assert c.get("/api/health").json()["verses"] > 16000
        home = c.get("/api/p/ramesh-demo").json()
        assert home["today_dose"]["status"] == "set"
        c.post("/api/p/ramesh-demo/dose", json={"event": "dinner_digested", "value": True})
        assert c.post("/api/p/ramesh-demo/dose", json={"event": "taken"}).json()["status"] == "taken"
        r = c.post("/api/p/ramesh-demo/unwell", json={"flag": "chest"}).json()
        assert r["action"] == "emergency"
        assert any(a["kind"] == "red_flag" for a in c.get("/api/v/course/c-ramesh").json()["alerts"])
        assert c.get("/api/pramana/fhir/c-ramesh").json()["resourceType"] == "Bundle"

def test_dose_blocked_after_day_7():
    with TestClient(app) as c:
        c.post("/api/demo/reset")
        assert c.post("/api/v/course/c-anil/dose", json={"ml": 50}).status_code == 400

SIG = "data:image/png;base64,iVBORw0KGgo="

def test_consent_before_join_and_dose():
    with TestClient(app) as c:
        c.post("/api/demo/reset")
        home = c.get("/api/p/meera-demo").json()
        assert home["panchakarma"]["en"]["stages"][0]["key"] == "purva"
        assert len(home["consent_forms"]["snehapana"]["mr"]["clauses"]) == 3
        assert c.post("/api/p/meera-demo/join", json={"lang": "en"}).status_code == 400
        assert c.post("/api/v/course/c-meera/dose", json={"ml": 30}).status_code == 400
        bad = {"kind": "snehapana", "name": "Meera S.", "signature": SIG, "read_mode": "self", "clauses": ["no_guarantee"]}
        assert c.post("/api/p/meera-demo/consent", json=bad).status_code == 400
        ok = {**bad, "clauses": ["no_guarantee", "not_safe", "extra"], "media": False}
        assert c.post("/api/p/meera-demo/consent", json=ok).json()["consents"]["snehapana"]["signed"]
        assert c.post("/api/p/meera-demo/join", json={"lang": "en"}).status_code == 200
        assert c.post("/api/v/course/c-meera/dose", json={"ml": 30}).status_code == 200
        v = c.get("/api/v/course/c-meera").json()
        assert "signature" not in v["consents"]["snehapana"]

def test_no_stool_holds_dose_and_between_question():
    with TestClient(app) as c:
        c.post("/api/demo/reset")
        c.post("/api/p/ramesh-demo/dose", json={"event": "stool_morning", "value": False})
        c.post("/api/p/ramesh-demo/dose", json={"event": "dinner_digested", "value": True})
        assert c.post("/api/p/ramesh-demo/dose", json={"event": "taken"}).status_code == 400
        assert any(a["kind"] == "no_stool" for a in c.get("/api/v/course/c-ramesh").json()["alerts"])
        c.post("/api/p/ramesh-demo/dose", json={"event": "stool_morning", "value": True})
        assert c.post("/api/p/ramesh-demo/dose", json={"event": "taken"}).json()["status"] == "taken"
        d = c.post("/api/p/ramesh-demo/dose", json={"event": "hungry"}).json()
        assert "hunger_min" in d
        d = c.post("/api/p/ramesh-demo/dose", json={"event": "between", "value": True, "what": "tea"}).json()
        assert d["ate_between"] == {"value": True, "what": "tea"}

def test_procedure_log_then_grade_and_meal_note():
    with TestClient(app) as c:
        c.post("/api/demo/reset")
        c.post("/api/v/course/c-ramesh/samyak", json={})
        assert c.post("/api/v/course/c-ramesh/grade", json={"grade": "madhyama"}).status_code == 400
        c.post("/api/v/course/c-ramesh/log", json={"type": "bp", "time": "07:00", "sys": "120", "dia": "80", "pulse": "76"})
        c.post("/api/v/course/c-ramesh/log", json={"type": "drug", "time": "07:05", "name": "Madanaphala yoga"})
        for t in ("07:20", "07:25", "07:15"):
            log = c.post("/api/v/course/c-ramesh/log", json={"type": "vega", "time": t, "vtype": "kapha"}).json()
        assert log["vegas"] == 3 and [e.get("n") for e in log["entries"] if e["type"] == "vega"] == [1, 2, 3]
        c.post("/api/v/course/c-ramesh/log", json={"type": "vega", "time": "07:30", "vtype": "pitta", "blood": True})
        assert any(a["kind"] == "vega_blood" for a in c.get("/api/v/course/c-ramesh").json()["alerts"])
        log = c.post("/api/v/course/c-ramesh/log/remove", json={"i": 4}).json()
        assert log["vegas"] == 3
        c.post("/api/v/course/c-ramesh/log/save", json={"antiki": "Pittanta", "doctor_note": "Settled well"})
        assert c.post("/api/v/course/c-ramesh/log", json={"type": "note", "text": "late"}).status_code == 400
        plan = c.post("/api/v/course/c-ramesh/grade", json={"grade": "madhyama"}).json()
        assert plan["slots"][0]["time"] == "dinner"
        c.post("/api/v/course/c-ramesh/meal_note", json={"n": 2, "text": "Add lauki"})
        assert c.get("/api/p/ramesh-demo").json()["plan"]["slots"][1]["vaidya_note"] == "Add lauki"

def test_case_paper_prefill_save_accept_lock():
    with TestClient(app) as c:
        c.post("/api/demo/reset")
        v = c.get("/api/v/course/c-anil/case").json()
        paper = v["paper"]
        assert paper["status"] == "draft" and paper["demographics"]["name"] == "Anil K."
        assert paper["pradhana"]["vegas"] == "8" and paper["pradhana"]["antiki"] == "Pittanta" and paper["pradhana"]["shuddhi"] == "pravara"
        assert v["diet"]["pravara"]["meals"] == 12 and v["diet"]["madhyama"]["meals"] == 8 and v["diet"]["avara"]["meals"] == 4
        assert c.get("/api/v/course/c-anil").json()["case_paper"]["status"] == "none"
        paper["demographics"]["occupation"] = "Teacher"; paper["pariksha"]["nadi"] = "Kapha-Vata"
        assert c.post("/api/v/course/c-anil/case", json=paper).json()["paper"]["demographics"]["occupation"] == "Teacher"
        # Ramesh's paper (dose ladder prefilled) and a missing field block acceptance
        r = c.get("/api/v/course/c-ramesh/case").json()["paper"]
        assert r["purva"][0]["dose_ml"] == "30" and r["purva"][0]["jeerna"]
        r["demographics"]["chief_complaints"] = ""
        c.post("/api/v/course/c-ramesh/case", json=r)
        bad = c.post("/api/v/course/c-sunita/case/accept", json={})
        assert bad.status_code == 400 and "Koshtha" in bad.json()["detail"]
        a = c.post("/api/v/course/c-anil/case/accept", json={}).json()["paper"]
        assert a["status"] == "accepted" and a["accepted_by"] == "Vaidya A. Kulkarni" and a["pariksha"]["nadi"] == "Kapha-Vata"
        assert c.get("/api/v/course/c-anil").json()["case_paper"]["status"] == "accepted"
        assert c.post("/api/v/course/c-anil/case", json=paper).status_code == 400
        assert c.post("/api/v/course/c-anil/case/accept", json={}).status_code == 400
        assert c.post("/api/v/course/c-anil/case/reopen").json()["paper"]["status"] == "draft"
