# Codex Handoff — VentureTwin Core Alpha 0.2.0

> **Current continuation (29 November 2026):** The header and older checkpoint below are historical. Local `main` matched `origin/main` at `ac2f251` before this work. The new C18 mission planner in `services/api/app/validation.py` provides provisional sample targets and evidence collection instructions; the main dashboard displays them. 39 backend tests and six synthetic benchmark checks pass on Windows; dashboard JavaScript syntax passes. Playwright verified the live Evidence Lab mission flow and all four rendered plans. Core is not stable. The existing `scripts/start.sh` file-mode-only local change was left untouched. Next: add customer funnel and experiment tracking.

> **Next continuation:** C03 bottom-up customer funnel now exists at `/api/v1/customers/funnel` and in Startup Studio. Browser entry → calculate → explicit apply → finance recomputation was verified with founder-supplied example inputs; 42 backend tests pass. Evidence updates trigger fresh priorities and missions. Core remains incomplete. Next: persist per-segment provenance, add real experiment tracking, verify market adapter and complete the remaining Plan 1 gates. The earlier line above is historical for the prior commit.

> **Latest continuation:** The category-filtered OpenStreetMap adapter and its offline fallback have 44 passing backend tests; Market Battlefield category selection and unavailable state were browser verified. One real Overpass call timed out, so live source lookup is still unverified. Remaining high-priority Core work: preserve segment provenance in saved cases, real experiment tracking, integrated operations/proof, and full Plan 1 release gates.

> **Current handoff:** Typed customer funnel segments now travel with saved cases, reports and proof receipts; legacy receipts without this optional field still replay. 46 backend tests and six synthetic benchmark assertions pass. Market live query is unverified due timeout. Next priorities: actual experiment records and customer funnel validation, operational accounting integration, broader judge challenge/proof contract, and the remaining Plan 1 acceptance gates. No `core-stable` tag has been created.

**Latest source:** Current GitHub development branch `feat/venturetwin-core-alpha-0-2` once synchronized; local workspace `C:\clashofcommits\fin02-twinventure`. Never assume main or remote has the source until checked.

**Latest verified progress:** 29 backend tests pass, 6 independent synthetic fixture checks pass, Python compiles and Node syntax checks pass. The existing War Room browser smoke was verified in the previous milestone; advanced browser smoke did not complete in this environment and is pending.

**Implemented in this iteration:** `market_evidence.py` (user-owned source ledger, competitor distances, price comparisons, conflict detection, explicit evidence revision), `working_capital.py` (deterministic stock/reorder/lead/credit and cash-vs-profit model), `copilot.py` (restricted genuine-model tool router), `reporting.py` (reproducible detailed report) and new `/advanced` HTML/JS/CSS UI. Added `tests/test_advanced.py` and expanded CI syntax checks.

**Still unverified or incomplete:** live provider research; evidence source authenticity; statistically calibrated demand; integration of working capital with Monte Carlo; full LLM tool-using assistant; customer validation experiment system; advanced operations; multi-user auth and security; Next.js compilation; empirical commercial benchmark studies.

---

## Exact checkpoint

A real Python + dependency-free HTML application has been written and tested. In the original authoring environment:

- Backend `pytest`: 29 tests passed (also verified served static UI files and rejected overlarge strategy/report workloads).
- Independent numeric benchmarking: 6/6 synthetic checks passed; `docs/benchmark_results.json` records actual environment-specific timings.
- Playwright browser exercised six navigation surfaces with the actual FastAPI TestClient as a transport shim (browser networking policy blocked localhost). Tested finance execution, 10k scenario, adversarial search, 9 rescue candidates, CSV preview/apply and proof generation/replay. Zero captured browser JS exceptions.
- `services/api/app/static/` is the **working demo frontend** (no npm dependencies).
- `apps/web/` contains a more ambitious Next.js/TypeScript draft, but npm registry access timed out; `npm install`/`next build` and TypeScript typechecking are **NOT verified**. Do not replace stable demo until checked.
- Live market adapter is disabled by default and has NOT been verified. It does not invent competitor businesses.
- Optional external LLM idea draft exists but was NOT tested against live provider; otherwise clearly labeled offline rule-based draft runs.
- SQLite stores immutable simulation records and new evidence versions. DB contents are ignored by Git.

### Existing endpoints

- `GET /health`, `GET /` and `/docs`.
- `GET /api/v1/demo`, `POST /api/v1/ideas/interpret`, `POST /api/v1/market/context`, `GET /api/v1/ai/status`.
- `POST /api/v1/finance/forecast`, `POST /api/v1/simulation/run`, `GET /api/v1/runs/{id}`.
- `POST /api/v1/scenarios/compare`, `POST /api/v1/pricing/options`, `POST /api/v1/risks`, `POST /api/v1/lineage`.
- `POST /api/v1/attack/find`, `POST /api/v1/autopsy/explain`, `POST /api/v1/reverse/solve`.
- `POST /api/v1/rescue/search`, `POST /api/v1/strategies/compare`, `POST /api/v1/challenges`.
- `POST /api/v1/evidence/pilot-import`, `/api/v1/evidence/apply-update`, `/api/v1/evidence/priorities`, `/api/v1/validation/missions`.
- `POST /api/v1/proofs`, `/api/v1/proofs/verify`, `/api/v1/reports`, `GET /api/v1/evaluation/benchmarks`.

## First tasks when Codex becomes available

**P0 — make this repo durable on the user's machine**
1. Confirm contents in `C:\clashofcommits\fin02-twinventure`, preserve any pre-existing user files.
2. Run setup, backend tests and working frontend through `scripts/start.ps1`.
3. If `gh` is available and authenticated, create a NEW private `MysteryMindz/fin02-twinventure` repo and push `main` + `core-alpha-0.1.0`. Otherwise have user create an empty repo at github.com/new, then `scripts/push-to-github.ps1`. Do not pretend push succeeded until verified.
4. Add GitHub issue tracking or project board as useful, one issue per P1 package.

**P1 — reliability and financial correctness**
1. Improve per-variable provenance and cash/working-capital accounting; add large property-based suite (cash conservation, monotonicity subject to price elasticity, margin impossibility, zero-day behavior).
2. Review stochastic model distribution choices, correlated shocks, startup survival at t=0 and economic interpretability.
3. Implement performance/resource budgets, API rate limiting, error handling and data isolation before any public deployment.
4. Improve action lead times and feasible constraints in Rescue Lab; support no-rescue conditions and Pareto tradeoffs.

**P1 — PS completeness and competitive differentiation**
1. Upgrade real market intelligence with licensable source adapters, source timestamps, locality and evidence logs. Do not invent sources.
2. Add structured full customer-segmentation/demand-funnel validation and experiments. Keep assumptions explicitly editable.
3. Complete interactive Assumption DNA per-variable graph with source references, not just formula dependencies.
4. Implement genuinely tool-grounded Copilot with strict output provenance; do not let LLM produce financial numbers.
5. Expand Validation Missions with sample planning and measurable decision thresholds.
6. Expand benchmark harness beyond synthetic arithmetic into independent competing baselines and measurable user tasks; record the truth, including failures.

**P2 — frontend polish**
1. Run `npm install`, `npm run lint`, `npm run build` in `apps/web` and repair compiler errors. Primary static UI must remain runnable while migrating.
2. Connect all UI views and routes to real API responses; add loading/error/empty states and mobile/accessibility checks.
3. Add saved scenario comparisons, source-aware competitor maps and mission tracking.
4. Capture screenshots + genuine demo video; update official eight-slide deck with real app results rather than proposal screenshots.

**P3 — Ultimate only AFTER Core is independently complete**
- Follow `plan.md` sections U3.1–U3.15. Do not break stable Core contracts.

## Guardrail: do not overclaim

The template decks, `plan.md`, and full feature lists are product targets. This alpha DOES NOT have real calibrated market demand, a production security review, a mature multi-industry model, live-source reliability, historical backtesting, or a completed 29/29 Core acceptance gate. See `docs/IMPLEMENTATION_STATUS.md` for progress details.

## Quick commands

```powershell
cd C:\clashofcommits\fin02-twinventure
.\scripts\setup.ps1
.\scripts\tests.ps1
.\scripts\start.ps1
# Browser: http://127.0.0.1:8000/
# REST docs: http://127.0.0.1:8000/docs
```

## First test case to verify independently

Synthetic fixture: ₹4,00,000 capital, ₹2,50,000 setup, 60 orders/day, 26 days, ₹120 price, ₹50 unit variable cost, ₹80,000 fixed, ₹15,000 marketing. Monthly profit ₹14,200; break-even 53 whole orders/day. Sustained 25% demand loss: operating loss ₹13,100 per month and first negative cash in month 12. Verify these through API and the live browser UI.

### Alpha 0.2.1 continuation
Read `services/api/app/operations_simulation.py` and its four regression tests. Next integrate this explicitly versioned operational model into strategy comparisons, replay/proof and main War Room. Do not silently change old proof results. New advanced UI button needs browser smoke coverage. 33 backend tests and six synthetic benchmark checks passed locally.

### Latest checkpoint: Core Alpha 0.2.2
Read the latest section of IMPLEMENTATION_STATUS.md. New module `operational_decisions.py` and `/api/v1/operations/{attack,rescue,proofs,proofs/verify}` are wired into Advanced Lab. Run `python scripts/browser_advanced.py` (optional Chromium path argument), backend pytest and benchmark script. The browser test uses an in-process transport shim, not live networking. Preserve old engine versions. Do not tag stable until the full section 1.16 checklist in plan.md passes. GitHub remote synchronization is not confirmed; inspect remote history before pushing, never force-push.

### 29 November continuation: replayable judge challenge

The live static War Room now calls `POST /api/v1/challenges`, shows the resulting attack, autopsy, reverse solve, rescue and shocked conditional cash chart, and offers saved replay and JSON download. `GET /api/v1/challenges/{id}` exports the exact stored record; `/replay` recomputes and checks the digest. Seeded surprise and reset are wired. 50 backend tests passed, and the challenge/replay/export flow was exercised in a live local Chromium browser. This is still Core alpha. Read `docs/IMPLEMENTATION_STATUS.md` and `plan.md` for the open release gates. Preserve the pre-existing local mode-only change in `scripts/start.sh`.

### Latest continuation: validation observation log

`POST /api/v1/validation/observations` records an explicitly labeled user-entered experiment outcome, and `/list` retrieves records for the exact case fingerprint. The Evidence Lab form uses these routes. It does not update demand or assert a user report is verified; the pilot CSV update is separate. A live local browser saved a synthetic record, and 52 backend tests plus 10 synthetic benchmark checks passed. Keep the Core release gate open until actual evidence, security/accessibility checks and submission artifacts are complete.

### Latest continuation: competitor review in the dashboard

Market Battlefield now accepts founder-entered competitor records through `/api/v1/market/evidence-review` and sends them into the Markdown viability report. The comparison can be refreshed after price/location edits. Live local Chromium tested a clearly synthetic UI entry and clear action; no real competitor was authenticated. 53 backend tests pass. Optional live OSM retrieval remains unverified after a previous timeout.

### Latest continuation: pilot provenance guard

An accepted observed daily-order CSV no longer promotes an otherwise synthetic or founder-estimate business case to globally observed status. The evidence preview retains the observation label. A focused regression and the full 54-test backend suite pass. Continue per-variable provenance and release gates; do not tag `core-stable` yet.

### Latest continuation: per-variable assumption sources

`BusinessCase.assumption_sources` is an optional validated map from current numeric inputs to labeled source references and digests. Pilot CSV and selected evidence updates attach one record to the changed variable. Formula lineage, report and proof include it; old proofs remain verifiable. Manual UI edits clear the edited variable's source. Live local Chromium checked synthetic pilot import through lineage display. 57 backend tests pass. The full interactive evidence graph, independent source verification and other Core release gates are still open.

### Latest continuation: challenge missions and offline integration

Judge Challenge Mode now saves and displays proposed validation missions after attack, autopsy, reverse solve and rescue. An offline synthetic integration test checks challenge creation through pilot update, priority refresh, proof verification and unchanged original challenge replay. Live local browser displayed the next mission. 58 backend tests pass; independent real evidence, full security/accessibility checks and the official submission artifacts remain open.

### Latest continuation: mobile Core flow and scenario reset

The static Core UI now has usable mobile navigation, keyboard Escape and focus return, and accessible tablet icon labels. Live Chromium checked 390px, 768px and 1280px layouts. A full synthetic flow found and fixed stale judge stress after pilot evidence acceptance: new-case forecasts now start from the baseline, with prior run data still stored separately. Editing an assumption or shock clears stale metrics, run and proof pointers; global reset reloads the original fixture. Financial Twin and Decision Proof now warn when a stress scenario remains active and offer a baseline action; this was checked on desktop and mobile. The browser verified the updated baseline forecast, independent proof replay, edited-price invalidation and reset. Backend tests remain 58 passing and synthetic checks remain 10/10. Core is still alpha; do not tag `core-stable` while the release gates in `plan.md` remain open. Preserve the existing local `scripts/start.sh` mode change.

### Latest continuation: evidence decision impact

The existing Evidence Lab before/after closing-cash panel now includes a backend-computed cash delta, month-one profit comparison and first cash-shortfall timing under the same baseline. An API regression checks these values against independent forecast calls. Local Chromium verified the synthetic fixture and the 390px panel layout. No market accuracy or actual customer-validation claim follows from the synthetic example. See `docs/IMPLEMENTATION_STATUS.md` for remaining Core gates.
