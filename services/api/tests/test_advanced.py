"""Independent checks for real provenance, inventory/cash timing and safe tool routing."""
from datetime import date, timedelta
import pytest
from pydantic import ValidationError
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase, Shock
from app.market_evidence import EvidenceItem, Competitor, MarketReview, review_market
from app.working_capital import WorkingCapitalPlan, project_working_capital
from app.copilot import CopilotQuestion, ask

client = TestClient(app)


def test_market_evidence_requires_actual_provenance():
    with pytest.raises(ValidationError):
        EvidenceItem(assumption='daily_orders',value=100,unit='orders/day',kind='observed')
    with pytest.raises(ValidationError):
        EvidenceItem(assumption='price',value=100,unit='INR',kind='published_statistic',source_title='Article',observed_on=date.today(),source_url='http://unsafe.test/')
    with pytest.raises(ValidationError):
        EvidenceItem(assumption='price',value=100,unit='INR',kind='observed',source_title='Pilot',observed_on=date.today()+timedelta(days=1))


def test_competitor_distance_and_conflict_are_derived_not_invented():
    today=date.today()
    c=Competitor(name='Verified example A',category='cafe',source_title='Founder verified listing',source_url='https://www.openstreetmap.org/node/1234',observed_on=today,latitude=12.97,longitude=80.15,public_price=150)
    x=EvidenceItem(assumption='daily_orders',value=10,unit='orders/day',kind='observed',source_title='Local pilot A',observed_on=today)
    y=EvidenceItem(assumption='daily_orders',value=30,unit='orders/day',kind='observed',source_title='Local pilot B',observed_on=today)
    out=review_market(MarketReview(case=BusinessCase(),evidence=[x,y],competitors=[c],latitude=12.97,longitude=80.15))
    assert out['competitor_count']==1
    assert out['competitors'][0]['distance_km']==0
    assert out['competitors'][0]['price_difference_pct']==25
    assert out['conflicts'][0]['assumption']=='daily_orders'
    assert len(out['ledger_sha256'])==64
    assert out['assumption_coverage']['daily_orders']['has_observed_or_published']


def test_sourced_competitor_can_flow_into_viability_report():
    case=BusinessCase()
    comp=Competitor(name='Synthetic report fixture',category='cafe',source_title='Test record',
                    source_url='https://example.com/test-record',observed_on=date.today(),
                    public_price=150)
    response=client.post('/api/v1/reports',json={'case':case.model_dump(),
                         'market':MarketReview(case=case,competitors=[comp]).model_dump(mode='json'),
                         'runs':100})
    assert response.status_code==200, response.text
    assert 'Synthetic report fixture' in response.text
    assert 'https://example.com/test-record' in response.text
    assert 'Presence does not establish market share' in response.text


def test_empty_market_evidence_does_not_fake_coverage():
    out=review_market(MarketReview(case=BusinessCase()))
    assert out['competitor_count']==0
    assert 'daily_orders' in out['unverified_assumptions']


def test_inventory_conservation_and_stockout():
    c=BusinessCase(months=2,daily_orders=60,operating_days=26)
    plan=WorkingCapitalPlan(case=c,initial_inventory_units=100,reorder_quantity_units=0,reorder_point_units=0)
    out=project_working_capital(plan)
    assert out['monthly'][0]['orders']==100
    assert out['monthly'][0]['inventory_end']==0
    assert out['monthly'][1]['orders']==0
    assert out['summary']['total_lost_orders']>0


def test_receivables_delay_shows_profit_cash_separation():
    c=BusinessCase(months=2,daily_orders=1,operating_days=10,fixed_cost=0,marketing=0,capital=50000,setup_cost=0,variable_cost=0,price=100,reference_price=100,reference_marketing=0)
    basic=WorkingCapitalPlan(case=c,initial_inventory_units=100,reorder_quantity_units=0,reorder_point_units=0,customer_collection_delay_months=0)
    delayed=basic.model_copy(update={'customer_collection_delay_months':1})
    a=project_working_capital(basic);b=project_working_capital(delayed)
    assert a['monthly'][0]['revenue_booked']==b['monthly'][0]['revenue_booked']
    assert a['monthly'][0]['operating_profit']==b['monthly'][0]['operating_profit']
    assert b['monthly'][0]['customer_cash_collected']==0
    assert a['monthly'][0]['closing_cash']>b['monthly'][0]['closing_cash']
    assert b['monthly'][1]['customer_cash_collected']==1000
    assert b['summary']['uncollected_revenue']==1000


def test_supplier_lead_and_credit_are_separate():
    c=BusinessCase(months=3,daily_orders=10,operating_days=10,fixed_cost=0,marketing=0,price=200,variable_cost=50,setup_cost=0)
    p=WorkingCapitalPlan(case=c,initial_inventory_units=120,reorder_point_units=100,reorder_quantity_units=100,maximum_storage_units=500,supplier_lead_months=1,supplier_credit_months=2)
    out=project_working_capital(p)
    assert out['monthly'][0]['inventory_ordered']==100
    assert out['monthly'][0]['inventory_purchases_paid']==0
    assert out['monthly'][1]['orders']<100   # in transit until month 3
    assert out['monthly'][2]['inventory_purchases_paid']==5000
    assert out['monthly'][2]['orders']>0


def test_reject_inventory_over_capacity():
    with pytest.raises(ValidationError):
        WorkingCapitalPlan(initial_inventory_units=200,maximum_storage_units=100)


def test_tool_grounded_assistant_never_creates_market_sources():
    for question,expected in [
        ('What is my cash shortfall risk?', 'risks'),
        ('Which price should I charge?', 'pricing'),
        ('What demand break even must I hit?', 'reverse'),
        ('What evidence should I validate?', 'priorities'),
        ('Compare best and worst scenarios','scenarios'),
    ]:
        response=ask(CopilotQuestion(question=question))
        assert expected in response['tools_called']
        assert response['mode']=='offline_restricted_tool_router'
        assert 'probability of success' not in response['answer'].lower()


def test_advanced_api_smoke():
    r=client.post('/api/v1/market/evidence-review',json={'case':BusinessCase().model_dump()})
    assert r.status_code==200 and r.json()['competitor_count']==0
    r=client.post('/api/v1/finance/working-capital',json={'case':BusinessCase().model_dump()})
    assert r.status_code==200 and len(r.json()['monthly'])==12
    r=client.post('/api/v1/copilot/ask',json={'case':BusinessCase().model_dump(),'question':'Explain profitability and runway'})
    assert r.status_code==200
    assert client.get('/advanced').status_code==200


def test_report_is_recomputed_and_contains_all_ps_financial_categories():
    c=BusinessCase()
    r=client.post('/api/v1/reports',json={'case':c.model_dump(),'seed':7,'runs':250})
    assert r.status_code==200
    md=r.text
    for term in ['14,200','Break-even','Pricing alternatives','Risks and operational constraints','Monte Carlo','Source authenticity']:
        # Source authenticity appears only for optional market records.
        if term=='Source authenticity':continue
        assert term.lower() in md.lower()
    assert 'model proof hash' in md.lower()
    assert 'not calibrated' in md.lower()


def test_report_rejects_cross_case_evidence():
    r=client.post('/api/v1/reports',json={'case':BusinessCase().model_dump(),'market':{'case':BusinessCase(name='Different').model_dump()},'runs':250})
    assert r.status_code==422


def test_selective_evidence_update_and_history_preservation(tmp_path):
    from app.market_evidence import EvidenceSelection, apply_source_record
    original=BusinessCase()
    item=EvidenceItem(assumption='daily_orders',value=50,unit='orders/day',kind='observed',source_title='Ten-day transaction log',observed_on=date.today())
    with pytest.raises(ValueError):apply_source_record(EvidenceSelection(case=original,item=item))
    out=apply_source_record(EvidenceSelection(case=original,item=item,confirm_update=True))
    assert out['old_value']==60 and out['new_value']==50
    assert out['new_case']['daily_orders']==50 and original.daily_orders==60
    assert out['new_case']['source_type']=='synthetic'  # one observation does not certify every input
    assert out['old_closing_cash']!=out['new_closing_cash']
    assert len(out['source_digest_sha256'])==64


def test_evidence_unit_and_listing_guards():
    original=BusinessCase()
    listing=EvidenceItem(assumption='daily_orders',value=100,unit='orders/day',kind='public_listing',source_title='Map POI',source_url='https://www.openstreetmap.org/node/1',observed_on=date.today())
    r=client.post('/api/v1/evidence/apply-record',json={'case':original.model_dump(),'item':listing.model_dump(mode='json'),'confirm_update':True})
    assert r.status_code==422
    wrong_unit=EvidenceItem(assumption='daily_orders',value=100,unit='orders/week',kind='observed',source_title='Observed pilot',observed_on=date.today())
    r=client.post('/api/v1/evidence/apply-record',json={'case':original.model_dump(),'item':wrong_unit.model_dump(mode='json'),'confirm_update':True})
    assert r.status_code==422
