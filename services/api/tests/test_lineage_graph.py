"""Assumption DNA directed formula graph: numeric consistency and provenance."""
from fastapi.testclient import TestClient

from app.engine import monthly_forecast
from app.lineage_graph import build_lineage
from app.main import app
from app.models import BusinessCase

client = TestClient(app)


def test_dependency_graph_has_no_dangling_edges_and_matches_engine():
    for case in (BusinessCase(), BusinessCase(daily_orders=400, stock_limit_per_month=350),
                 BusinessCase(price=35, variable_cost=50), BusinessCase(operating_days=0)):
        baseline = monthly_forecast(case)
        results = {
            "revenue": baseline["monthly"][0]["revenue"],
            "operating_profit": baseline["monthly"][0]["operating_profit"],
            "closing_cash": baseline["summary"]["closing_cash"],
            "break_even": baseline["summary"]["break_even_daily_whole_orders"],
        }
        for metric, expected in results.items():
            result = build_lineage(case, metric)
            graph = result["graph"]
            assert graph["output_value"] == expected
            assert graph["output_node"] == metric
            ids = {node["id"] for node in graph["nodes"]}
            assert len(ids) == len(graph["nodes"])
            assert set(ids) >= {edge["from"] for edge in graph["edges"]}
            assert set(ids) >= {edge["to"] for edge in graph["edges"]}
            assert all(edge["to"] != edge["from"] for edge in graph["edges"])


def test_ancestor_subgraph_does_not_confuse_month_one_with_horizon_cash():
    case = BusinessCase(months=6, monthly_growth=0.1)
    graph = build_lineage(case, "closing_cash")["graph"]
    assert "total_operating_profit" in {node["id"] for node in graph["nodes"]}
    assert graph["output_value"] == monthly_forecast(case)["summary"]["closing_cash"]


def test_sources_are_always_unverified_and_consumed_by_same_graph():
    case = BusinessCase(assumption_sources={
        "daily_orders": {"basis": "founder_estimate", "value": 60,
                         "source_title": "Founder-entered survey projection"}})
    result = client.post("/api/v1/lineage", json={
        "case": case.model_dump(mode="json"), "metric": "revenue"})
    assert result.status_code == 200
    data = result.json()
    assert data["graph"]["graph_version"] == "assumption-dna-0.2.0"
    inputs = {v["field"]: v for v in data["inputs"]}
    assert inputs["daily_orders"]["source_title"] == "Founder-entered survey projection"
    nodes = {v["id"]: v for v in data["graph"]["nodes"]}
    assert nodes["daily_orders"]["source_type"] == "founder_estimate"
    assert nodes["daily_orders"]["verified_external_source"] is False
    assert nodes["revenue"]["value"] == monthly_forecast(case)["monthly"][0]["revenue"]


def test_lineage_graph_rejects_unknown_metric():
    res = client.post("/api/v1/lineage", json={"case": {}, "metric": "model_accuracy"})
    assert res.status_code == 422
