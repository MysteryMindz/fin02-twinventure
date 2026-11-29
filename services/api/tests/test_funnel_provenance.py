from app.models import BusinessCase, CustomerSegment, Shock
from app.proof import create_proof, digest, verify_proof
from app.reporting import render_report
from app.insights import scenarios


def test_customer_funnel_inputs_survive_proof_and_report():
    segment = CustomerSegment(name="Office | workers", channel="Walk-ins", reachable_people_per_month=1000,
                              purchase_conversion=.1, orders_per_customer_per_month=2,
                              basis="founder_estimate", source_note="Founder estimate")
    case = BusinessCase(daily_orders=200 / 26, customer_segments=[segment], source_type="founder_estimate")
    proof = create_proof(case, Shock(), 42, 100)
    assert proof['case']['customer_segments'][0]['name'] == 'Office | workers'
    assert verify_proof(proof)['valid']
    report = render_report(case, Shock(), 42, 100)
    assert 'Office \\| workers' in report
    assert 'founder supplied' in report
    named = scenarios(case)['scenarios']
    assert named[1]['case']['customer_segments'][0]['name'] == 'Office | workers'
    assert named[0]['case']['customer_segments'] == []


def test_pre_funnel_proof_remains_replayable():
    old = create_proof(BusinessCase(), Shock(), 42, 100)
    old['case'].pop('customer_segments')
    old['digest_sha256'] = digest({k: v for k, v in old.items() if k != 'digest_sha256'})
    assert verify_proof(old)['valid']
