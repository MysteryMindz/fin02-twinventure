# Architecture Notes

## Implementation today

Browser (single-origin static HTML/CSS/JS from FastAPI) → typed JSON REST API → deterministic finance, sampled market shocks, grid attack, finite strategy search, evidence update and proof → SQLite offline snapshots.

The external LLM idea parser is optional and limited to draft hypotheses. It does not calculate money or assign verified source status. Overpass competitor lookup is optional, disabled by default, and fails safely. Public data licenses must be reviewed before enabling it.

## Contracts that Ultimate must reuse

- `BusinessCase`, `Shock` — versioned Pydantic models in `services/api/app/models.py`.
- `monthly_forecast` and `simulate` — deterministic/stochastic numerical core.
- `attack`, `autopsy`, `rescue`, `reverse` — tools over the same underlying finance model.
- `preview` — transparent Gamma-Poisson evidence update preview; full versioned evidence schema is still TODO.
- `proof.create_proof`, `proof.verify_proof` — canonical SHA-256 integrity and same-model replay.
- `storage` — replace SQLite with PostgreSQL adapter only after preserving existing replay tests.

## Upgrade architecture

1. Add domain modules without duplicating financial equations across apps.
2. Add PostgreSQL, migrations and per-user tenant isolation before making it a multi-user online product.
3. Add job workers for long simulations and robust optimization; include job status, cancellation and CPU/memory budgets.
4. Extend market-data adapters with license records, timestamps, geographies and evidence provenance.
5. Add dedicated financial and operations archetype plugins instead of pretending the current order-based model fits SaaS.
6. Add actual observational backtesting and calibrated uncertainty before external prediction claims.

See `plan.md` for the exact Core vs Ultimate scope and full work package order.
