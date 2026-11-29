# Financial Operations Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Complete each item with failing tests first, green tests, and commits.

**Goal:** Finish bounded Core financial/operations integration, solvable cash constraints and actionable rescue comparisons without altering legacy proof results.

**Architecture:** Keep `core-0.1.0` finance/proof unchanged and additive. Reuse `working_capital.py` and `operations_simulation.py` for opt-in inventory/settlement accounting. New typed API contracts use a dedicated backend router; do not modify static UI or agents' owned files.

**Tech Stack:** Python 3.14, Pydantic 2, FastAPI, numpy, pytest.

**Spec:** `plan.md`, C06/C08/C09/C14/C15/C16 and §1.10–1.11.

## Global constraints
- No changes to `main`, Render, frontend, `demo_safety.py`, `lineage_graph.py` or evidence modules.
- Preserve `MODEL_VERSION=core-0.1.0` and old receipts byte-for-byte; additive new endpoints with explicitly versioned outputs.
- No invented supplier terms, tax, loan, or empirical success odds. Worktree `feat/financial-core-completion` only.
- Recompute candidate answers from actual engine; verify feasibility/constraint bounds; paired common random numbers.

## Review focus
- A negative-margin case must never invent a demand solution.
- Stock, replenishment, delays and purchases must reconcile cash and profit.
- A paid rescue cannot earn cash before activation or escape spending limit.
- Zero demand/days/capacity must never satisfy impossible break-even.
- Typed APIs must reject inconsistent or huge workloads.

### Task 1: Operations and cost reconciliation
**Files:** `app/working_capital.py`, `app/operations_simulation.py`, `app/financial_integration.py` (new), `tests/test_financial_integration.py`.
**Interfaces:** `IntegratedFinanceRequest(plan: WorkingCapitalPlan, startup: StartupCostAllocation)` and `project_integrated_finance(req)`; opt-in summary combines cost categories, deterministic inventory ledger, stochastic simulated risk under same case/shock.
- [x] RED hand-computable fixtures for inventory cost, settlement and stock caps; test bad category allocation.
- [x] GREEN implement integrated, validated model and inventory/cash reconciliation using existing functions.
- [x] Full pytest, benchmark and commit.

### Task 2: Reverse solve targets
**Files:** `app/financial_constraints.py`, `tests/test_financial_constraints.py`.
**Interfaces:** `ConstraintSolveRequest`, `solve_financial_constraint()` supports max fixed expenses, min added capital and demand cash target with model recomputation.
- [x] RED feasible/infeasible/range-bound cases with substitution and no false answers.
- [x] GREEN bounded analytic and monotonic calculations, optional detailed audit.
- [x] Full pytest, benchmark and commit.

### Task 3: Timed operational rescues with paired uncertainty
**Files:** `app/operational_decisions.py`, `app/operations_simulation.py`, `tests/test_timed_rescue.py`.
**Interfaces:** `TimedRescueRequest` with fixed predeclared options, activation month, monetary costs, spend cap, runway/risk target. Comparison reuses same seed draws and returns cost/risk/closing-cash tradeoffs.
- [x] RED for activation delay, cost deduction, no-rescue and identical paired zero.
- [x] GREEN implement versioned opt-in timed policy path; obey cash/accounting and constraints; no guessed feasibility.
- [x] Full pytest/benchmark and commit.

### Task 4: Additive API exposure and coordination
**Files:** `app/financial_routes.py` (new router), narrow `app/main.py` router include, `tests/test_financial_routes.py`, shared Agent 3 status.
- [x] RED requests for new endpoints, validation and replay stability.
- [x] GREEN wire opt-in APIs; verify previous routes and receipt replay.
- [x] Full pytest/benchmark, git diff check, push only owned branch, update status with exact limitations.
