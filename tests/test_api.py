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
