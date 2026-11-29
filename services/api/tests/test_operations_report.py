from app.models import BusinessCase, Shock
from app.proof import digest
from app.reporting import render_report
from app.working_capital import WorkingCapitalPlan, project_working_capital


def test_operations_report_preserves_inputs_and_monthly_cash_evidence():
    case = BusinessCase(months=2)
    shock = Shock(demand_drop=.2)
    plan = WorkingCapitalPlan(case=case, shock=shock, customer_collection_delay_months=1,
                              supplier_credit_months=2)
    result = project_working_capital(plan)
    report = render_report(case, shock, seed=42, runs=100, operations=plan)
    assert digest(plan.model_dump(mode='json')) in report
    assert '| customer_collection_delay_months | 1 |' in report
    assert '| supplier_credit_months | 2 |' in report
    assert 'Operational monthly cash evidence' in report
    assert f'| 1 | {result["monthly"][0]["revenue_booked"]:,.2f} |' in report
    assert 'Not integrated into the Monte Carlo' in report
