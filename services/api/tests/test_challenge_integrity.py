"""Saved replay records must never borrow altered or invalid controls."""
from copy import deepcopy

from app.challenge_session import ChallengeRequest, calculate_challenge, verify_challenge
from app.models import BusinessCase


def recorded_challenge():
    controls = ChallengeRequest(case=BusinessCase(months=3), runs=100, grid_steps=2).model_dump(mode='json')
    return {'kind': 'judge_challenge', 'controls': controls,
            'result': calculate_challenge(ChallengeRequest.model_validate(controls))}


def test_replay_rejects_modified_outer_controls_even_when_result_digest_is_valid():
    original = recorded_challenge()
    assert verify_challenge(original)['valid']
    tampered = deepcopy(original)
    tampered['controls']['case']['daily_orders'] += 10
    result = verify_challenge(tampered)
    assert result['valid'] is False
    assert 'control' in result['reason'].lower()


def test_replay_rejects_malformed_records_instead_of_crashing():
    original = recorded_challenge()
    for bad in (None, {}, {'controls': None, 'result': original['result']},
                {'controls': original['controls'], 'result': None},
                {'controls': 'not-a-dict', 'result': original['result']}):
        result = verify_challenge(bad)
        assert result['valid'] is False
        assert result['reason']


def test_replay_rejects_invalid_case_controls_with_recomputed_digest():
    from app.proof import digest
    record = recorded_challenge()
    changed = deepcopy(record)
    changed['controls']['case']['price'] = -9
    changed['result']['controls']['case']['price'] = -9
    body = {k: v for k, v in changed['result'].items() if k != 'digest_sha256'}
    changed['result']['digest_sha256'] = digest(body)
    result = verify_challenge(changed)
    assert result['valid'] is False
    assert 'invalid' in result['reason'].lower()


def test_legacy_challenge_without_mission_metadata_remains_replayable():
    from app.proof import digest
    record = recorded_challenge()
    legacy = deepcopy(record)
    legacy['controls'].pop('experiment_costs')
    legacy['result']['controls'].pop('experiment_costs')
    for item in legacy['result']['missions']['missions']:
        for extra in ('model_assumption_to_update', 'execution_status', 'external_verification', 'source_basis'):
            item.pop(extra)
    body = {k: v for k, v in legacy['result'].items() if k != 'digest_sha256'}
    legacy['result']['digest_sha256'] = digest(body)
    assert verify_challenge(legacy)['valid']
