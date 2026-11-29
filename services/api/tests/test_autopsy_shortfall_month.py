"""C13 autopsy must explain the month when a cash shortfall first occurs."""
from app.decisions import autopsy
from app.engine import monthly_forecast
from app.models import BusinessCase,Shock


def test_autopsy_explains_first_shortfall_month_not_recovered_final_month():
    c=BusinessCase(capital=260000)
    shock=Shock(demand_drop=.95,start_month=2,duration_months=1)
    forecast=monthly_forecast(c,shock)
    assert forecast['summary']['first_cash_shortfall_month']==2
    assert forecast['monthly'][-1]['closing_cash']>0
    explained=autopsy(c,shock)
    assert explained['analysis_month']==2
    cash_stage=next(x for x in explained['stages'] if x['variable']=='closing_cash')
    assert cash_stage['after']==forecast['monthly'][1]['closing_cash']
    assert cash_stage['after']<0


def test_autopsy_defaults_to_horizon_when_no_cash_shortfall():
    c=BusinessCase()
    result=autopsy(c,Shock())
    assert result['analysis_month']==c.months
    expected=monthly_forecast(c)['monthly'][-1]['closing_cash']
    assert next(x for x in result['stages'] if x['variable']=='closing_cash')['after']==expected


def test_autopsy_explains_opening_cash_shortfall_before_month_one():
    case = BusinessCase(capital=100_000, setup_cost=150_000)
    shock = Shock(demand_drop=.5)
    forecast = monthly_forecast(case, shock)
    assert forecast['summary']['first_cash_shortfall_month'] == 0

    explained = autopsy(case, shock)
    assert explained['event'] == 'cash_shortfall'
    assert explained['analysis_month'] == 0
    assert explained['first_cash_shortfall_month'] == 0
    assert explained['analysis_basis'] == 'opening cash after setup, before month one'
    cash_stage = next(x for x in explained['stages'] if x['variable'] == 'cash_after_setup')
    assert cash_stage['after'] == -50_000
    assert cash_stage['delta'] == 0
