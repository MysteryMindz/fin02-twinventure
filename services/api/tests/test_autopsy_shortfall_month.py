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


def test_autopsy_dependency_graph_uses_the_first_shortfall_month_values():
    case = BusinessCase(capital=260_000)
    shock = Shock(demand_drop=.95, start_month=2, duration_months=1)
    result = autopsy(case, shock)
    graph = result['dependency_graph']

    assert graph['analysis_month'] == 2
    assert graph['output_node'] == 'closing_cash'
    assert graph['edges'] == [
        {'from': 'modeled_monthly_demand', 'to': 'fulfilled_orders'},
        {'from': 'fulfilled_orders', 'to': 'operating_profit'},
        {'from': 'cash_before_analysis_month', 'to': 'closing_cash'},
        {'from': 'operating_profit', 'to': 'closing_cash'},
    ]
    nodes = {node['id']: node for node in graph['nodes']}
    month = monthly_forecast(case, shock)['monthly'][1]
    assert nodes['modeled_monthly_demand']['stressed_value'] == month['demand']
    assert nodes['fulfilled_orders']['stressed_value'] == month['orders']
    assert nodes['operating_profit']['stressed_value'] == month['operating_profit']
    assert nodes['closing_cash']['stressed_value'] == month['closing_cash']
    assert nodes['cash_before_analysis_month']['stressed_value'] == monthly_forecast(case, shock)['monthly'][0]['closing_cash']


def test_opening_shortfall_dependency_graph_traces_capital_and_setup_only():
    result = autopsy(BusinessCase(capital=100_000, setup_cost=150_000), Shock())
    graph = result['dependency_graph']

    assert graph['analysis_month'] == 0
    assert graph['output_node'] == 'cash_after_setup'
    assert graph['edges'] == [
        {'from': 'starting_capital', 'to': 'cash_after_setup'},
        {'from': 'setup_cost', 'to': 'cash_after_setup'},
    ]
    assert {node['id'] for node in graph['nodes']} == {
        'starting_capital', 'setup_cost', 'cash_after_setup'
    }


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
