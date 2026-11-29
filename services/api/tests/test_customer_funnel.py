from fastapi.testclient import TestClient

from app.main import app
from app.models import BusinessCase


client = TestClient(app)


def test_two_distinct_segments_and_daily_conversion():
    case = BusinessCase()
    response = client.post("/api/v1/customers/funnel", json={"case": case.model_dump(), "segments": [
        {"name": "Office workers", "channel": "Walk-ins", "reachable_people_per_month": 1000,
         "purchase_conversion": .1, "orders_per_customer_per_month": 2, "basis": "founder_estimate"},
        {"name": "Students", "channel": "Campus", "reachable_people_per_month": 500,
         "purchase_conversion": .2, "orders_per_customer_per_month": 3, "basis": "synthetic"},
    ]})
    assert response.status_code == 200
    result = response.json()
    assert result["modeled_orders_per_month"] == 500
    assert result["suggested_daily_orders"] == 19.2308
    assert result["current_daily_orders"] == 60
    assert result["status"] == "assumption_based_hypothesis"
    assert len(result["segments"]) == 2


def test_funnel_rejects_invalid_conversion_and_unreferenced_observation():
    base = {"case": BusinessCase().model_dump(), "segments": [{"name": "Office workers", "channel": "Walk-ins",
            "reachable_people_per_month": 100, "purchase_conversion": 1.1, "orders_per_customer_per_month": 2}]}
    assert client.post("/api/v1/customers/funnel", json=base).status_code == 422
    base["segments"][0]["purchase_conversion"] = .1
    base["segments"][0]["basis"] = "reported_observation"
    assert client.post("/api/v1/customers/funnel", json=base).status_code == 422


def test_zero_operating_days_and_capacity_warning():
    case = BusinessCase(operating_days=0)
    segment = {"name": "Local buyers", "channel": "Walk-ins", "reachable_people_per_month": 100,
               "purchase_conversion": .5, "orders_per_customer_per_month": 2}
    result = client.post("/api/v1/customers/funnel", json={"case": case.model_dump(), "segments": [segment]}).json()
    assert result["suggested_daily_orders"] is None
    assert any("zero operating days" in warning for warning in result["warnings"])
    case.operating_days = 10
    case.staff_capacity_per_day = 5
    result = client.post("/api/v1/customers/funnel", json={"case": case.model_dump(), "segments": [segment]}).json()
    assert result["suggested_daily_orders"] == 10
    assert any("exceeds daily capacity" in warning for warning in result["warnings"])
