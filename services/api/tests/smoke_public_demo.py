"""Real-network smoke for a locally launched public-mode uvicorn (no Render mutations)."""
from __future__ import annotations
import httpx

BASE = "http://127.0.0.1:8766"
with httpx.Client(base_url=BASE, timeout=90) as creator, httpx.Client(base_url=BASE, timeout=90) as stranger:
    for path in ("/health", "/", "/advanced", "/docs"):
        response = creator.get(path)
        assert response.status_code == 200, (path, response.status_code, response.text[:200])
        print("OK GET", path)
    case = creator.get("/api/v1/demo").json()["case"]
    forecast = creator.post("/api/v1/finance/forecast", json={"case": case})
    assert forecast.status_code == 200 and forecast.json()["monthly"][0]["operating_profit"] == 14200
    print("OK forecast")
    sim = creator.post("/api/v1/simulation/run", json={"case": case, "runs": 10000, "seed": 71})
    assert sim.status_code == 200, sim.text[:300]
    run_id = sim.json()["run_id"]
    assert creator.get(f"/api/v1/runs/{run_id}").status_code == 200
    assert stranger.get(f"/api/v1/runs/{run_id}").status_code == 404
    print("OK seeded 10,000-path simulation and protected run")
    challenge = creator.post("/api/v1/challenges", json={"case": case, "runs": 100, "grid_steps": 2})
    assert challenge.status_code == 200, challenge.text[:300]
    url = "/api/v1/challenges/" + challenge.json()["challenge_id"]
    assert creator.get(url + "/replay").json()["valid"]
    assert stranger.get(url).status_code == 404
    assert stranger.get(url + "/replay").status_code == 404
    print("OK challenge replay and protected export")
    proof = creator.post("/api/v1/proofs", json={"case": case, "runs": 100})
    assert proof.status_code == 200, proof.text[:300]
    assert creator.post("/api/v1/proofs/verify", json={"certificate": proof.json()}).json()["valid"]
    print("OK proof verification")
    evidence = {"case": case, "csv_text": "date,orders,open_day,source_type\\n2026-11-01,20,1,synthetic\\n2026-11-02,21,1,synthetic\\n", "accept_update": True}
    evidence["csv_text"] = evidence["csv_text"].replace("\\n", "\n")
    refused = creator.post("/api/v1/evidence/apply-update", json={**evidence, "csv_text": evidence["csv_text"].replace("synthetic", "observed")})
    assert refused.status_code == 403, refused.text[:300]
    changed = creator.post("/api/v1/evidence/apply-update", json=evidence)
    assert changed.status_code == 200, changed.text[:300]
    print("OK evidence update")
    report = creator.post("/api/v1/reports", json={"case": case, "runs": 100})
    assert report.status_code == 200 and "VentureTwin" in report.text
    print("OK report generation")
    for route, body in [
        ("/api/v1/evidence/priorities", {"case": case}),
        ("/api/v1/validation/missions", {"case": case}),
        ("/api/v1/copilot/ask", {"case": case, "question": "What evidence should I validate next?"}),
    ]:
        result = creator.post(route, json=body)
        assert result.status_code == 200, (route, result.status_code, result.text[:300])
    print("OK evidence priority, missions, restricted copilot")
    bad = creator.post("/api/v1/simulation/run", json={"case": {**case, "months": 60}, "runs": 50000})
    assert bad.status_code == 422, bad.text[:300]
    print("OK oversized computational workload rejection")
print("SMOKE PASS")
