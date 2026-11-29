# VentureTwin — Core integration verification checkpoint

## Post-merge update (30 November 2026)

PR #1 merged into `main` as `7191e3c`; its tree matches the reviewed integration branch. The merged checkout plus release revision check passed 155 backend tests, 10/10 synthetic benchmarks, 13 local Chrome regression journeys and the local public-host smoke. The public Render URL is reachable but served older JavaScript and allowed cross-session access to a synthetic saved run. The historical pre-merge policy and release blockers below describe the earlier integration checkpoint; the current blocker is deployment and live verification of the session-protected main build. Do not tag Core stable: 18 of 29 Core capabilities remain partial.

Date: 2026-11-29 (Asia/Kolkata)
Branch: `feat/core-integration-20261129`
Base: `main` at `d825c27`

## Integrated verified branches

- `feat/public-safety` — streamed request-body limits, best-effort one-hour cookie session grants, creator-only saved challenge/run reads in public mode, public smoke and isolation regression tests.
- `feat/financial-core-completion` — additive cost breakdown, demand reverse-solve boundary fixes, finite-catalog rescue Pareto subset.
- `feat/decision-core-completion` — bounded evidence-priority sensitivity probes, source-basis planning weights, explicit experiment budgets and validation mission linkage.
- `feat/demo-qa` — three-step Founder Assumptions Wizard and live six-input browser regression.
- `feat/assumption-dna` — real financial formula dependency DAG and interactive four-metric tracer.

The merge conflicts in `static/app.js` and `static/style.css` were resolved by retaining both the wizard and the Assumption DNA interfaces.

## Latest cross-agent integration audit (2026-11-30)

- All five independent feature branch tips are ancestors of the isolated integration branch: QA, Assumption DNA, Public Safety, Financial Core, Decision Core.
- Merged eight missing commits from security, financial and decision teams, preserving both idea extraction contracts, creator-only public run grants and signed simulation replay.
- On merged branch: 154 backend tests passed, 10/10 independent synthetic checks passed; 11 actual local Chrome workflows passed and Render-style localhost public HTTP smoke passed.
- GitHub CI and real external Render host must be checked for the new merge head before release. Main remains unchanged; branch is not tagged Core stable.

## Additional coordinator implementation

- Financial Twin and Markdown report now display model-computed setup-cost payback, including when it is not reached in the forecast horizon; Chrome payback fixture (60 vs 100 daily orders) and report tests pass.
- Financial Twin now explicitly identifies month-one requested, capacity-fulfilled and unfulfilled orders and the limiting stock/staff/equipment constraint, using the existing financial forecast values; the real Chrome stock-bottleneck fixture (1,000 fulfilled vs 4,200 unfulfilled) passed.
- Exported Markdown viability report now reconciles month-one fixed expenses, marketing, variable procurement, total costs and profit with the same financial kernel; two new independent tests pass including a temporary supply shock.
- Display month-one startup/operating costs using the same `/finance/forecast` `cost_breakdown` numbers as the engine; source assumptions are not authenticated.
- Display limited non-dominated rescue candidate subset from `/rescue/search` without claiming global optimization or guaranteed feasibility.
- Explicit founder-stated currency and daily-order amounts now appear as unverified suggestions on the idea page and may be reviewed in the Founder Wizard; the model is not silently updated. Four API regression tests and a real Chrome accepted-input workflow passed.
- Extend `/reverse/solve` with `solve_for=capital` (additional starting capital) and `solve_for=fixed_cost` (maximum affordable aggregate monthly fixed expense), both recalculated through the canonical financial engine. The default demand solver remains backward compatible; the War Room exposes all three choices. Five new API tests and real Chrome round-trip checks pass.
- Failure Autopsy now traces the actual first modeled cash-shortfall month rather than showing only the final horizon after a temporary shock. Two regression tests cover an early shortfall followed by recovery and a no-shortfall baseline.
- Proof tab now lists up to eight recent simulation snapshots in the current browser session and restores an older saved run through the creator-only API; local Chrome public-mode test with two runs and restored assumptions passed. This is ephemeral browser history, not full multi-user durable history.
- Source provenance no longer mislabels founder edits as synthetic or untouched synthetic defaults as founder evidence: direct numeric edits record an explicit unverified founder-estimate source; unchanged fixture values retain synthetic per-variable labels; an unchanged setup Wizard preserves the synthetic case. Both provenance Chrome tests passed.
- Direct Financial Twin/War Room input edits now reject out-of-range, empty, non-integer operating-day or otherwise invalid numeric values without corrupting the saved case or discarding prior valid results; real Chrome regression covers four invalid entries.
- Market Battlefield experiment budget editor: changing cost invalidates stale evidence priorities and mission results and passes founder-entered expenses to both relevant real APIs. Budget validation now matches the backend's ₹10,000,000 maximum; invalid values preserve the last valid ranking.
- Update local public-host smoke to retain server-issued HttpOnly session cookie when replaying a saved challenge, consistent with the new public safety controls.

## Verification on combined branch

- Backend regression suite: **154 tests passed**, with one third-party Starlette/httpx deprecation warning.
- Numerical benchmark: **10/10 independent synthetic assertions passed**.
- `node --check services/api/app/static/app.js`: passed.
- Local actual Chrome smoke: three-step Founder Wizard, invalid input rejection and mobile 390px; passed.
- Local Chrome six-input PS-FIN-02 changes; stale financial outputs invalidated; passed.
- Local Chrome Assumption DNA: revenue, operating profit, closing cash and break-even; mobile width no overflow; passed.
- Local Chrome cost breakdown and rescue candidate comparison; passed.
- Local Chrome editable experiment budget updates real evidence priorities; passed.
- Local Chrome all three reverse solver modes (demand, capital, fixed costs); passed.
- Local Chrome explicit founder-text financial numbers, review and application through the Wizard; passed.
- **Real Chrome public-mode full judge journey:** forecast → attack → rescue → synthetic pilot evidence revision → new case → proof export and verification; passed.
- Render-style single-worker localhost HTTP smoke: /health, /, /advanced, /docs, synthetic case, finance, Monte Carlo, challenge replay, proof verification and report; passed.
- Tests are **synthetic or local browser/HTTP**, not evidence of real-world business prediction accuracy.

## Release blockers — DO NOT TAG CORE STABLE

1. Actual public Render URL and live external session smoke have not been verified by this coordinator.
2. Main branch remains untouched while Render Blueprint is being provisioned.
3. 29-feature Core acceptance matrix is not fully green (main register initially 11 tested-alpha, 18 partial); some advanced features are still partial.
4. No robust login / tenant isolation, formal source authentication, CSRF-hardening or durable authenticated ownership; session grants are in-process and can be lost on restart.
5. Real customer validation, market-source coverage, full industry archetypes, detailed working capital in the central model and generalized rescue/solvers remain incomplete.
6. Monte Carlo frequencies are conditional on assumptions; evidence inputs and experiment budgets are founder-provided/illustrative, not externally calibrated.

## Integration policy

Keep the current Render-facing `main` unchanged until its public baseline is verified. Then merge this tested integration branch into `main` and rerun CI plus live external smoke. Avoid staging the Windows file-mode-only change to `scripts/start.sh` or runtime timestamp-only `docs/benchmark_results.json`.
