# Implementation Status — Core Alpha 0.2.2+

## Current integration checkpoint (30 November 2026)

Latest verified public baseline: `2499165e35b606a35f2f4eede967a1d28211327c`. Full live idea/model/simulation/attack/rescue/evidence/proof browser journey passed with zero page or HTTP errors; public session isolation and committed asset match passed. Current candidate fixes opening-cash autopsy and stale pilot preview; 156 backend tests and 10/10 synthetic numerical checks pass locally. Verify each new deployed revision before claiming it live. Core remains partial and no `core-stable` tag is warranted.


PR #1 merged into `main` as `7191e3c`, with the combined feature tree matching the reviewed integration head. The merged checkout plus release revision check passed **155 backend tests**, **10/10 synthetic benchmark assertions**, 13 local Chrome regression journeys, and a local Render-style HTTP smoke. On 30 November 2026, live commit `6d02901` passed revision and committed-asset checks, a synthetic Chrome judge journey, and separate-session saved-run/challenge denial. This supersedes the historical 58-test checkpoint below. The feature matrix remains **11 tested alpha / 18 partial** and Core is not stable. Verify every later deployed commit independently.

**Assessment:** Work-in-progress; NOT full Core release. Statuses do not imply market prediction accuracy or readiness to deploy as a public multi-user service.

- `tested_alpha` features: **11**; partial capabilities: **18**; total specification IDs **29**.
- Backend unit/integration tests: **58 passed** on Windows in the latest continuation; historical checkpoints below retain their original counts.
- Independent synthetic checks: **10/10 passed**; actual machine-specific timing in `benchmark_results.json`.
- Browser flow checked using Playwright against the live local FastAPI server for validation missions, customer funnel, evidence update and per-variable lineage, observation log, founder-entered competitor review and Judge Challenge Mode including export and replay. The latest pass also checked mobile navigation at 390px, tablet and desktop layouts, and challenge → evidence revision → baseline forecast → proof verification.
- Next.js scaffold not build-verified due npm registry connectivity. The dependency-free FastAPI-served UI is the tested frontend.
- FIN-02 GitHub `main` was synchronized and the validation-mission update was pushed as `4b723ba`; further changes are tracked below.
- All example input records are SYNTHETIC unless explicitly labeled otherwise.

| ID | Feature | Status | Implementation notes |
|---|---|---|---|
| C01 | Idea-to-model parser | partial | Offline hypothesis drafts and optional external LLM; no full financial idea extraction. |
| C02 | Founder assumptions wizard | partial | Typed numeric input forms; incomplete guided onboarding and all-industry questions. |
| C03 | Customer Validation Lite | partial | Bottom-up multi-segment estimate with explicit apply; typed inputs preserved in report/proof. User-entered experiment observations can be logged, but no representative customer study exists. |
| C04 | Market Battlefield | partial | Dashboard now accepts founder-entered sourced competitors, computes review and carries records into report; category-aware OSM/Overpass adapter retains attribution. Live provider query timed out; source authenticity is unverified. |
| C05 | Assumption DNA | partial | Formula lineage now uses per-variable source labels, references and digests for updated inputs; report/proof retain them. Interactive evidence dependency DAG and source authentication pending. |
| C06 | Cost Builder | partial | Separate working-capital/inventory cash timing module adds stock purchase, receivables, payables and loan cash timing; still not part of core Monte Carlo. |
| C07 | Pricing Studio | tested_alpha | Six-price model-based sensitivity table; customer elasticity assumed. |
| C08 | Financial Twin Lite | tested_alpha | Monthly revenue/profit/cash, capacity-adjusted break-even and first shortfall; simplified settlement. |
| C09 | Operations Lite | partial | Capacity limits plus deterministic inventory replenishment, procurement lead/credit, stockouts and collection delays; queueing/stochastic operations pending. |
| C10 | Monte Carlo Engine | tested_alpha | 10k seeded paths, persistent shared macro shock, P10/P50/P90 and shortfall frequency. |
| C11 | Scenario Lab | tested_alpha | Favorable, baseline, downside narrative cases and adjustable shocks. |
| C12 | Break My Startup | tested_alpha | Bounded grid adversarial search with shock budget; no continuous optimality proof. |
| C13 | Failure Autopsy | partial | Computed stage deltas; graph visualization and empirical causal basis not complete. |
| C14 | Reverse Solve | partial | Minimum daily demand / closing-cash target bisection; not generalized to other variables. |
| C15 | Startup Rescue Lab | partial | Finite pre-launch costed interventions and no-feasible result; no lead-time optimizer. |
| C16 | Strategy Arena | partial | Paired Monte Carlo deltas, but no full Pareto portfolio comparison. |
| C17 | Risk Radar | tested_alpha | Rule-based deterministic liquidity, margin, break-even, capacity and evidence risk triggers. |
| C18 | Validation Missions | partial | Proposed methods, provisional sample targets and decision checks; observations can be logged for an exact case snapshot. No verified real experiment or statistical power calculation. |
| C19 | Tool-grounded AI Copilot | partial | Restricted offline grounded assistant dispatches real forecast/risk/price/scenario/reverse/priorities tools; full LLM orchestration pending. |
| C20 | Interactive War Room | tested_alpha | Tested static browser app with true backend calls, attack/rescue and chart. |
| C21 | Scenario Replay | partial | SQLite saved runs/retrieval; source version and strategy history schema still shallow. |
| C22 | Viability Report | tested_alpha | Multi-section Markdown report with monthly forecast, scenario analysis, Monte Carlo, risks, pricing, priorities and optional source/cash-timing sections. |
| C23 | Offline Demo Fixture | tested_alpha | Fully working offline synthetic coffee-kiosk demo without cloud/Node. |
| C24 | Quality & Transparency | partial | 58 backend tests, 10 synthetic benchmark checks, live browser validation/funnel/lineage/observation/competitor/challenge flows; mobile navigation and three viewport widths checked. Full accessibility/security audits outstanding. |
| C25 | Real Evidence Import | tested_alpha | Strict CSV validation, Gamma-Poisson update, new case snapshot and backend-computed before/after cash, profit and shortfall comparison; real-data validation absent. |
| C26 | Decision Proof Certificate | tested_alpha | SHA-256 digest and recomputation verification; not cryptographic source authentication. |
| C27 | Judge Challenge Mode | partial | Saved bounded attack/autopsy/reverse/rescue and proposed missions, editable controls, seeded surprise, event log, JSON export, exact replay and no-feasible state; full judge rehearsal pending. |
| C28 | Benchmark Harness | partial | 10 independent synthetic checks across four pinned cases and shock/search behavior, with local timing; no market/vendor empirical baseline. |
| C29 | Evidence Priority Engine | partial | Sensitivity/decision-flip/cost heuristic; not formal expected value of information. |

## Open release blockers

1. Complete source-backed market/competitor and customer validation; independent data quality checks.
2. Finish per-variable evidence graph, richer cost/accounting and inventory timing.
3. Implement lead times, full rescue constraints, Pareto trade-offs and validation sample planning.
4. Add complete tool-grounded AI Copilot with safe simulation tool access.
5. Verify and optionally migrate to the Next.js UI after npm install/build/typechecks; otherwise keep static app.
6. Add production security/data isolation/rate limits, property-based testing, CI green checks, and accessibility review.
7. Independently assess forecast calibration against actual observed business data before predictive claims.
8. Update the organizer eight-slide PPTs with genuine demo screenshots, team details, measured claims and citations.
9. Run all six judge-proof acceptance gates from the plan with unscripted inputs and archived evidence.

## 29 November mobile and state-integrity checkpoint

- Added a mobile navigation drawer with Escape/backdrop close, focus return and labeled tablet icons. Checked 390px, 768px and 1280px layouts in local Chromium; no horizontal overflow in the tested views.
- Fixed stale challenge state after a pilot evidence update. Accepting a new case now clears the old stress shock, challenge, run pointer and computed outputs before recalculating priorities and missions. Editing an assumption or shock also removes stale metrics and proof pointers. Financial Twin and Decision Proof show an active-stress warning with a return-to-baseline action. Global reset reloads the original synthetic fixture and clears session state.
- Live browser flow: synthetic base forecast ₹14,200 month-one profit; saved judge challenge and exact replay; synthetic pilot CSV preview and new case acceptance; updated baseline forecast -₹15,466 month-one profit; proof receipt independently verified. These figures are conditional synthetic-model outputs, not observed business results.
- Current checks: 58 backend tests pass, 10/10 pinned synthetic benchmark assertions pass, JavaScript syntax check passes. The full Core release gate remains open.
- Evidence Lab now displays the calculated change in closing cash, month-one profit and first cash-shortfall timing after acceptance. In the synthetic fixture, closing cash changed from ₹3,20,400 to -₹35,592 and the first shortfall moved from none in the horizon to month 10. These are model outputs under the same baseline assumptions, not measured startup outcomes.

## Continuation

Codex starts at `AGENTS.md`, then `docs/CODEX_HANDOFF.md` and `plan.md`. Do not tag `core-stable` until release gates pass.

## Alpha 0.2.1 checkpoint
- 33 backend tests passed; 6/6 synthetic benchmarks passed.
- New `/api/v1/simulation/operations` endpoint and Advanced Lab button model stochastic demand/cost, inventory, procurement and customer/supplier settlement delays, and debt payments together. Independent model version `operations-0.1.0`; original proof and rescue models unchanged. JavaScript syntax checked; new button browser interaction not yet verified.
- Remaining integration: unify operational scenario engine with attack/rescue, saved runs and certificates; no empirical calibration.

## Alpha 0.2.2 checkpoint
- 37 backend tests passed; independent synthetic benchmark script passed.
- Operational attack enumerates bounded shock grid with common random numbers; rescue compares seven pre-launch options with illustrative costs, shortfall constraint and Pareto frontier. No mid-horizon intervention or global optimum claimed.
- Operational receipts save immutable run IDs and verify full seeded results; original receipts remain unchanged.
- Advanced Lab buttons exercised in Chromium with in-process FastAPI transport (live navigation blocked by environment). No JS exceptions in five tested actions.
- Windows push script checks remote names before querying origin; Windows execution not tested. GitHub synchronization remains unverified.
- Core release gates remain open; next work: customer funnel, validation sampling, source-backed market adapter, intervention timing, copilot, full browser and security checks. Ultimate not started.

## 29 November 2026 continuation
- Confirmed local `main` and `origin/main` both at `ac2f251` before editing. Preserved the pre-existing Windows file-mode change on `scripts/start.sh`.
- Fresh baseline: 37 backend tests passed; six synthetic numerical checks passed on Python 3.14/Windows. Benchmark timings in `benchmark_results.json` are local measurements, not vendor comparisons.
- C18 validation missions now give concrete collection methods, provisional sample targets, evidence fields and decision checks. The dashboard displays these details. No customer observations were collected; sample targets are planning minimums, not statistical power calculations.
- Post-change: 39 backend tests passed; `node --check` passed for the updated dashboard script. Playwright opened the live local FastAPI app, clicked Evidence Lab and Generate validation missions, and observed all four plans with sample, evidence and decision fields. The only browser console error was a missing favicon (`/favicon.ico` 404).
- Core still incomplete. Next: implement customer funnel and observed evidence tracking before claiming C03/C18 complete.

## Plan 1 continuation: customer demand model
- C03 now has a multi-segment bottom-up calculator: reachable people × purchase conversion × orders per buyer. The API validates bounds and source notes, labels all results as hypotheses, warns about overlapping segments and capacity, and needs an explicit click before changing daily orders. The browser flow was checked from segment entry through finance recomputation (200 monthly orders, 7.6923 daily orders, ₹24,000 month-one revenue in the tested founder-assumption case).
- The evidence-update UI now invalidates stale funnel output and refreshes evidence priorities and validation missions after a new case snapshot is accepted. A live browser test accepted the labeled synthetic CSV, observed changed closing cash, and displayed refreshed rankings and missions.
- 42 backend tests passed after C03 changes. The C03 result is not a representative customer study; per-segment evidence persistence, customer experiment tracking and all Core release gates still require work.

## Plan 1 continuation: market context adapter
- The optional OpenStreetMap/Overpass adapter now uses a fixed allowlist of category-to-tag mappings, includes point/way/relation listings, reads way centers, and returns source links, fetch time, attribution and coverage limits. It does not infer sales or market share.
- A mocked provider response and unsupported/offline cases pass tests; the live local browser verified category selection and honest unavailable state. One small real Overpass request timed out, so live source retrieval and actual locality coverage remain unverified.
- 44 backend tests pass. Core C04 and the market-integrity release gate remain open until a live source query succeeds and its data quality is reviewed.

## Plan 1 continuation: preserved demand lineage
- Customer segment inputs are now typed fields in a case snapshot. Explicit funnel application stores them; manual demand/day edits and accepted pilot evidence clear them because those later numbers have a different basis. Reports and new proof receipts retain the inputs; a regression check replays a pre-funnel receipt.
- The model equations and `MODEL_VERSION` are unchanged. A backward-compatible optional field was added to the case schema, and old proof payloads lacking it remain verifiable. Optimistic scenarios clear the original funnel metadata when they alter demand.
- 46 backend tests and six synthetic benchmark assertions pass. This is provenance for founder inputs, not source authenticity or observed conversion data.

## Plan 1 continuation: Judge Challenge Mode

- A valid founder case and bounded shock/target controls now generate a saved challenge with computed attack, autopsy, reverse solve, rescue search, a step log and SHA-256 digest. The saved JSON can be exported and replayed against the current model version; altered saved content is rejected by digest verification. It is an internal reproducibility check, not external source authentication.
- The War Room has seeded surprise controls, explicit reset, a visible 2,000-path challenge cap and a conditional cash chart computed for the selected worst feasible shock. Changed founder controls clear stale challenge outputs. The zero-capacity and no-feasible-rescue paths are covered by tests.
- 50 backend tests and 10 synthetic benchmark checks passed. Live local Chromium checked challenge creation, conditional cash metric, exact replay and JSON download. The only console error was the pre-existing missing favicon. Full judge rehearsal, evidence import within one challenge session and accessibility/security release gates remain open.

## Plan 1 continuation: independent synthetic baselines

- The benchmark script now records an actual UTC timestamp, compares first-month finance with independent spreadsheet-style arithmetic for baseline, staff bottleneck, stock bottleneck and zero operating days, and checks a bounded attack against a slider-only shock. All 10 checks passed on the local Windows/Python 3.14 run. This is internal model correctness evidence, not an observed business outcome or vendor performance study.

## Plan 1 continuation: validation observation log

- Added case-fingerprint-scoped, immutable local SQLite observations with explicit assumption, metric, value, unit, sample size, method, source label, source note and optional dates. A reported observation requires a source note and start/end dates. Entries are labeled unverified; saving one never changes a model input. The existing pilot CSV flow remains the explicit path for updating demand.
- The Evidence Lab can save a clearly synthetic example or user-entered observation, refresh the log for the current case, and shows provenance and verification status. Live local Chromium saved and displayed a synthetic record. 52 backend tests and 10 synthetic benchmark assertions pass. No real study or external source authentication was performed.

## Plan 1 continuation: founder-supplied competitor review

- Market Battlefield now exposes the existing source-aware competitor review API: the founder enters a name, category, HTTPS source, observation date and optional comparable price. The review shows price difference and unknown distance when no competitor coordinates exist, plus an unverified-source warning and missing evidence coverage. It can be refreshed after case inputs change or cleared. Viability report export includes the entered records and source URLs.
- Live local Chromium added and cleared an explicitly synthetic UI test record and displayed its computed 25% price difference. A report integration test checks the source appears in the Markdown report. 53 backend tests pass. No real competitor was authenticated and live Overpass retrieval is still unverified.

## Plan 1 continuation: pilot provenance correction

- Accepting a single observed order-count CSV now preserves the case's synthetic/founder-estimate label instead of marking every other assumption as observed. The returned evidence preview still records the observed source type for the demand update. A regression test covers synthetic and founder-estimate cases; 54 backend tests pass. Per-variable provenance remains a separate open Core requirement.

## Plan 1 continuation: per-variable assumption sources

- `BusinessCase` now accepts bounded, validated source records tied to the current value of each numeric input. Pilot CSV and explicitly selected evidence record updates attach a digest and source label only to the changed variable. Manual UI edits remove the stale source for that variable; the customer funnel records its hypothesis basis without globally promoting every case input. Formula lineage, viability reports and new proof receipts preserve the records. Old receipts without this optional field remain replayable.
- The live local browser accepted the synthetic pilot fixture, reran the forecast and displayed daily-order lineage with a synthetic source label and CSV digest. Three new regression tests cover pilot provenance, value mismatch, selected source/report/proof replay and older proof compatibility. 57 backend tests pass. No source was externally authenticated, and an interactive graph remains open.

## Plan 1 continuation: challenge-to-validation integration

- Saved judge challenges now include proposed, unexecuted validation missions alongside the bounded attack, autopsy, reverse solve and rescue results. The event log and War Room show the next mission and its collection method.
- A new offline synthetic integration test traverses challenge creation, attack/autopsy/rescue/mission output, explicit pilot update, recalculated evidence priorities, proof creation/verification and exact original challenge replay after the update. Live local Chromium showed the proposed mission in the challenge panel. 58 backend tests pass. This verifies integration on a synthetic fixture, not real customer validation or a complete live judge rehearsal.


## 29 November 2026 — Assumption DNA computation graph

- Added a directed, formula-derived computational graph for revenue, operating profit, closing cash and daily-order break-even (C05).
- Numbers reuse the established monthly financial model; each source-labeled input remains explicitly unverified.
- Financial Twin now allows a judge to select each metric and inspect its dependency stages, formulas, values and input assumptions.
- Four focused tests and the original suite pass (65 tests). JavaScript syntax and all four interactive metrics passed local Chromium; 390px mobile showed no overflow.
- C05 remains partial: source authentication, extended operational lineage and empirical causal evidence are not established. The graph models baseline finance, not shock-modified Monte Carlo or detailed working capital.
- Developed on separate feat/assumption-dna branch to avoid interrupting the current Render deployment. Merge after confirming deployment baseline.

## 30 November judge challenge rehearsal

On public revision `2499165e35b606a35f2f4eede967a1d28211327c`, Chrome exercised a fresh six-control case: capital 450000, price 135, marketing 19000, variable cost 55, capacity/day 85 and demand/day 70. Bounds: demand .45, competitor .2, supply .3, shock budget 1.1, target cash 50000. The saved 2000-path challenge returned failure_found and feasible_candidate_found. UI exact replay passed, export was exercised, and creator retrieval returned 200. Applying the synthetic pilot revised demand to 48.7 while retrieval and exact replay of the old challenge still passed unchanged. At 390px content width equaled viewport width and the navigation drawer opened. This closes the focused live challenge rehearsal gap, not the full Core release gate or empirical validation. Temporary session/run data can reset when Render restarts.

## Operational comparison bridge — 30 November 2026

Acceptance checklist: settings persist within browser session; decimal/percent interest round trip; Financial Twin explicitly recalculates Core and deterministic operations for the same current case/shock; case/settings edits invalidate the comparison; report includes only a matching explicitly calculated plan; exported plan digest, inputs, shock, monthly cash and limitations are present. Local Chrome regression passed all checks and 390px layout; existing full judge journey also passed with zero errors. Backend: 157 tests, synthetic benchmark: 10/10. No new model arithmetic or proof schema; operational dynamics are still a separate model, not unified into Core Monte Carlo/attack/rescue. Per-release live verification remains required.

## Separate operational journey in Financial Twin

The retained operations plan can now run baseline operational Monte Carlo, bounded stress, costed rescue and verified/downloadable operational receipt directly in Financial Twin. Baseline path count is capped by 400000 path-months; search/rescue/receipt use 1000 common seeded paths. Receipt input shock is the found operational stress; unchanged rescue summary matches the receipt simulation. Core case/shock are untouched. Settings/case/shock/seed/budget changes invalidate state, and errors clear old outputs. Local Chrome regression covers the full sequence, stale clearing and 390px layout. Existing backend gate remains 157 passed and numeric fixtures 10/10. This closes a UI integration gap, not a claim of calibrated forecasts or one unified Core/operational model.
