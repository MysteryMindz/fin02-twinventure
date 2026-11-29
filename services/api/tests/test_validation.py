from fastapi.testclient import TestClient

from app.main import app
from app.models import BusinessCase
from app.validation import missions


def test_mission_plans_are_actionable_and_honest():
    result = missions(BusinessCase())
    assert result["status"] == "proposed_not_executed"
    assert len(result["missions"]) == 4
    assert "not statistical power" in result["limitations"]
    for mission in result["missions"]:
        assert mission["sample_target"]
        assert mission["evidence_to_record"]
        assert mission["decision_threshold"]
        assert mission["proposed_budget"] >= 0


def test_validation_route_exposes_plan_without_claiming_observations():
    response = TestClient(app).post("/api/v1/validation/missions", json={"case": BusinessCase().model_dump()})
    assert response.status_code == 200
    assert response.json()["status"] == "proposed_not_executed"
    assert all("sample_target" in mission for mission in response.json()["missions"])
