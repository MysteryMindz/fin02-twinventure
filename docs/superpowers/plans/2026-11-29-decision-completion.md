# VentureTwin Agent 4 Decision Completion Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans and test-driven-development, each RED then GREEN before implementation commits.

**Goal:** Finish testable decision workflows C01/C18/C19/C21/C27/C29 with honest offline behavior, immutable replay and usable experiments; do not claim empirical calibration.

**Architecture:** Extend only decision, validation, challenge, intake, and copilot modules and focused tests. Expose optional, backward-compatible controls through thin existing FastAPI endpoint wiring. Never change the finance engine, demo safety, Assumption DNA branch or static frontend.

**Tech Stack:** FastAPI/Pydantic, deterministic Python financial kernel, pytest, local SQLite, Git worktree.

**Spec:** `plan.md` Plan 1, `docs/FEATURE_STATUS.json`; agent handoff instructions in `C:\clashofcommits\VENTURETWIN_AGENT_4_DECISION_STATUS.md`.

## Global constraints
- Assigned branch `feat/decision-core-completion` only, no merge to main, no Render changes.
- C01–C29 Core only, preserve model/proof versions and old case snapshots.
- Treat founder reports as unverified; no fabricated market metrics, observed interviews, or formal expected value of information claims.
- Tests before code; full backend test suite plus 10 synthetic benchmarks before push.

## Review focus
- Malformed and conflicting replay control snapshots return invalid rather than server 500.
- Test cost budget overrides affect prioritization and mission proposed budget but do not mutate saved inputs.
- Sensitivity data remains within type bounds, and source labels do not confer verification.
- Offline idea extraction never fabricates prices/costs; ambiguous and unsupported categories remain flagged.
- Copilot handles loss/demand/pricing questions using actual Python tool returns, no unsourced external claims.

### Task 1: C29 and C18 actionable budget-aware experiments
**Files:** modify `services/api/app/decisions.py`, `validation.py`, `main.py`, `challenge_session.py`; add `tests/test_mission_costs.py`.
**Interfaces:** optional per-assumption cost overrides in `/api/v1/evidence/priorities`, `/api/v1/validation/missions`, and challenge request, retaining old default behavior.
- [ ] Write failing API and model tests for cost ranking, invalid budgets and explicit mission threshold fields; observe RED.
- [ ] Implement typed budget overrides and mission threshold, evidence source/measurement metadata; observe GREEN.
- [ ] Run full suite and commit focused change.

### Task 2: C27/C21 tamper-aware replay
**Files:** modify `challenge_session.py`, tests `test_challenge_integrity.py`.
**Interfaces:** stored controls and result controls must agree; verifier returns `valid:false` on malformed payload and mismatched digest instead of 500; never rewrites historical snapshot.
- [ ] Add failing tampered-control and malformed-record tests; observe RED.
- [ ] Validate exact snapshot equality before rerun; catch validation/data errors; return explanatory invalid result; observe GREEN.
- [ ] Run full suite and commit.

### Task 3: C01 offline idea-to-model extraction
**Files:** add `idea_intake.py` and `tests/test_idea_intake.py`, minimal endpoint change `main.py`.
**Interfaces:** deterministic, source-labeled numeric extraction ONLY from explicit founder wording; missing fields stay missing. Existing keys preserved; optional LLM fallback remains optional.
- [ ] Tests for user stated orders/price/monthly spend, ambiguous numbers, unsupported idea and offline provider; observe RED.
- [ ] Implement bounded parsing, missing inputs and explicit provenance in endpoint response; observe GREEN.
- [ ] Run full suite and commit.

### Task 4: C19 explainability and judge integration
**Files:** modify `copilot.py` (and focused tests); avoid financial engine.
**Interfaces:** clear evidence/assumption limitations, typed tool outputs and grounded response values. No fabricated simulation or external research.
- [ ] Add failing tool grounding and selected scenario/missions tests; observe RED.
- [ ] Make minimal deterministic typed routing changes; observe GREEN.
- [ ] Full suite, numerical benchmarks, branch diff/review, update agent status and push.
