"""Read-only exact replay for saved Core Monte Carlo simulations.

Digest is an internal tamper-evidence checksum, not cryptographic authenticity.
Legacy records did not contain a digest; replay can compare results but cannot
claim they were independently integrity-protected.
"""
from __future__ import annotations

from pydantic import ValidationError

from .models import BusinessCase, Shock, MODEL_VERSION, SimulationRequest
from .proof import digest
from .simulation import simulate


def verify_simulation_run(record: dict) -> dict:
    if not isinstance(record, dict) or not isinstance(record.get('result'), dict):
        return {'valid': False, 'digest_valid': False, 'reason': 'Malformed simulation record'}
    if record.get('kind') not in (None, 'simulation'):
        return {'valid': False, 'digest_valid': False, 'reason': 'Record is not a simulation'}
    claimed = record.get('digest_sha256')
    if claimed is not None and (not isinstance(claimed, str) or
                                digest({k: v for k, v in record.items() if k != 'digest_sha256'}) != claimed):
        return {'valid': False, 'digest_valid': False, 'reason': 'Saved run digest mismatch'}
    verified_digest = claimed is not None
    if record.get('model_version') != MODEL_VERSION:
        return {'valid': False, 'digest_valid': verified_digest,
                'reason': 'Different model version; exact replay unavailable'}
    try:
        request = SimulationRequest.model_validate({
            'case': record['case'], 'shock': record['shock'],
            'seed': record['seed'], 'runs': record['runs'],
        })
    except (ValidationError, TypeError, ValueError, KeyError):
        return {'valid': False, 'digest_valid': verified_digest,
                'reason': 'Invalid saved simulation inputs'}
    fresh = simulate(request.case, request.shock, seed=request.seed, runs=request.runs)
    match = digest(fresh) == digest(record['result'])
    return {'valid': match, 'digest_valid': verified_digest,
            'integrity_status': 'digest_verified_and_recomputed' if verified_digest else 'legacy_unsigned_recomputation_only',
            'reason': 'Exact replay' if match else 'Recomputed simulation differs from saved result',
            'model_version': MODEL_VERSION}
