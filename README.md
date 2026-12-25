# VentureTwin

What breaks first when a startup’s assumptions are wrong? Model an order-based business, introduce a setback and compare recovery plans under the same conditions.

[**Open public demo**](https://venturetwin-demo.onrender.com/) · [Judge demo](docs/JUDGE_DEMO.md) · [Implementation status](docs/IMPLEMENTATION_STATUS.md) · [Screenshots](#screenshots)

> **Project status:** Core alpha for order-based businesses using synthetic inputs. Not a production-grade or empirically calibrated financial advisor.

**Run a fair comparison**  
Save a baseline and keep the simulation seed fixed. Change one assumption, such as cost per order, then compare cash runway and inspect the evidence behind a proposed recovery.

![Illustrative VentureTwin workflow: Model: Assumptions & finance → Simulate: Seeded scenarios → Stress: Shock & rescue → Prove: Evidence & replay](docs/portfolio-flow.svg)

<sub>Animated workflow illustration; not a recording or performance result.</sub>

**A startup decision laboratory for founders.** VentureTwin connects editable business assumptions to financial forecasts, seeded simulations, adversarial stress tests, feasible rescue strategies, evidence updates, and reproducible decision receipts.

[![Core validation](https://github.com/MysteryMindz/fin02-twinventure/actions/workflows/ci.yml/badge.svg)](https://github.com/MysteryMindz/fin02-twinventure/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Stage: Core Alpha](https://img.shields.io/badge/stage-Core%20Alpha-orange)
![Model: order-based](https://img.shields.io/badge/model-order--based%20businesses-2e6ab3)

> **Status:** Working **Core alpha**, not a production-grade or empirically calibrated financial advisor. The application supports *order-based* businesses in INR. Example startup data is synthetic. The 29 Core capability targets are tracked honestly in [feature status](docs/FEATURE_STATUS.json). Ultimate is planned, not built.

**[Get started](#run-locally) · [Core workflow](#the-core-workflow) · [Judge demo](docs/JUDGE_DEMO.md) · [Deployment](docs/DEPLOYMENT.md) · [Launch film](docs/LAUNCH_VIDEO_BRIEF.md) · [Technical plan](plan.md)**

---

## One connected decision workflow

| Stage | What you can do | What the engine actually does |
| --- | --- | --- |
| **01. Discover** | Describe your business, customer segments and possible competitors | Drafts **unverified hypotheses**, calculates founder-entered demand funnels and keeps provenance labels |
| **02. Model** | Change setup capital, price, demand, fixed/variable costs, stock, capacity and marketing | Computes monthly revenue, margin, operating profit, simplified cash, runway and break-even |
| **03. Simulate** | Run favorable, baseline, downside and seeded Monte Carlo scenarios | Produces assumption-conditional outcomes, cash percentiles and modeled shortfall frequencies |
| **04. Break** | Apply market shocks or let the bounded Attack Engine find a damaging case | Recomputes effects within explicit shock budgets; it does not invent real-world events |
| **05. Rescue** | Compare constrained interventions and reverse-solve targets | Computes financial trade-offs and reports **no feasible rescue** when applicable |
| **06. Learn** | Import labeled pilot data, inspect assumption lineage and validation missions | Creates a new evidence-based assumption snapshot without overwriting earlier results |
| **07. Prove** | Export a viability report or verification receipt | Records model inputs, seeds and hashes and verifies same-model replay |

### Built for live challenges, not a static business-plan PDF

The **Startup War Room** lets a judge change demand, supply costs, pricing, marketing, competition or capital and immediately inspect which financial constraints break. The **Evidence Lab** then answers a different question: *how would a newly observed pilot change the conclusion?*

**What makes VentureTwin distinctive:** an integrated **research → model → attack → rescue → validate → replay** workflow. Monte Carlo, forecasting and AI planning are established techniques; our claim is about their connected, inspectable use—not invented algorithms or a proven ability to predict startup success.

## Screenshots

Screenshots below were captured from the actual local browser implementation. Figures shown are **synthetic examples**, not verified market performance.

| Startup Studio | Financial Twin |
| --- | --- |
| ![Startup Studio working UI](docs/screenshots/studio.png) | ![Financial Twin working UI](docs/screenshots/financial_twin_working.png) |
| **War Room** | **Rescue Lab** |
| ![Working War Room](docs/screenshots/war_room_working.png) | ![Rescue Lab](docs/screenshots/rescue_lab_working.png) |
| **Evidence Update** | |
| ![Evidence update workflow](docs/screenshots/evidence_update_working.png) | |

## Run locally

**Windows PowerShell** (Python 3.11+ recommended):

~~~powershell
git clone https://github.com/MysteryMindz/fin02-twinventure.git
cd fin02-twinventure
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start.ps1
~~~

Open:

- **http://127.0.0.1:8000/** — Startup Studio, Financial Twin, War Room, Evidence Lab and Decision Proof.
- **http://127.0.0.1:8000/advanced** — Advanced evidence, operations and decision-assistant workspace.
- **http://127.0.0.1:8000/docs** — interactive OpenAPI explorer.
- **http://127.0.0.1:8000/health** — application readiness.

No LLM API key, Node installation or external data source is required for the primary offline demo. The optional Next.js scaffold under `apps/web` is **not** the release UI and remains build-unverified.

**Run checks:**

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\tests.ps1
~~~

Or from the repository root:

~~~powershell
.\.venv\Scripts\python.exe -m pytest -q services/api/tests
.\.venv\Scripts\python.exe scripts/benchmark_core.py
node --check services/api/app/static/app.js
~~~

## Model truthfulness

The original synthetic kiosk case uses INR 400,000 capital, INR 250,000 setup, 60 daily orders, 26 operating days/month, INR 120 selling price, INR 50 unit variable cost and INR 95,000 combined fixed + marketing expense. Its **computed** first-month operating profit is INR 14,200; its operating break-even is 53 whole daily orders. A persistent hypothetical 25% demand drop makes monthly operating profit INR -13,100. These numbers are hand-checkable *model outputs*, not market research or business guarantees.

- **Evidence is not a prediction.** Records provided by founders and optional data adapters are labeled with provenance and limitations; sources are not automatically authenticated.
- **Monte Carlo frequencies are conditional** on the assumed distributions, not calibrated real-world startup-failure probabilities.
- **SHA-256 receipts prove integrity and reproducible computation**, not business success or third-party authenticity.
- **Live market integrations are optional**; OpenStreetMap/Overpass may be unavailable, and OpenStreetMap attribution/licensing applies.

The merged release checkpoint passed **155 backend tests** and **10/10 independent synthetic benchmark assertions**, plus 13 local Chrome regression journeys. See [implementation status](docs/IMPLEMENTATION_STATUS.md) and GitHub Actions for current evidence. These tests do not establish real-world forecast accuracy or completion of every Core acceptance gate.

## Host a shareable judge demo

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/MysteryMindz/fin02-twinventure)

The repo includes a [Render Blueprint](render.yaml) and a [deployment/runbook](docs/DEPLOYMENT.md). It deploys the **actual FastAPI application plus same-origin static frontend**, not a decorative landing-page mockup.

**Public demo:** [venturetwin-demo.onrender.com](https://venturetwin-demo.onrender.com/). On 30 November 2026, commit `6d02901` passed the external revision and committed-asset check, a live synthetic judge journey, and separate-session denial for saved runs and challenges. Run the [deployment check](docs/DEPLOYMENT.md) after every new deploy; a prior pass does not verify a later commit. Use only synthetic or intentionally public, non-sensitive inputs.

## Architecture

~~~text
Browser: / and /advanced (FastAPI static assets)
   ↓ same-origin JSON requests
FastAPI / Pydantic (validated contracts)
   ├── Founders + customer funnel + sourced evidence
   ├── Deterministic financial and working-capital calculations
   ├── Seeded Monte Carlo + shock search + rescue decisions
   ├── Validation missions + immutable evidence revisions
   ├── Versioned JSON proof, independent replay and Markdown report
   └── SQLite local snapshots (demo only; not multi-tenant)
~~~

Primary backend: **Python, FastAPI, NumPy, SciPy, SQLite**. Main browser UI: **HTML, CSS and JavaScript**. Optional external LLM: hypothesis drafting only; Python performs the numerical calculations.

The public service exposes its source revision at `/health`; verify it after each deployment. User authentication, durable multi-tenant storage, external-source validation and empirical model calibration are **unfinished** and are not represented as shipped.

## For developers and contributors

Read [AGENTS.md](AGENTS.md) for development rules, [plan.md](plan.md) for the frozen 29-feature Core acceptance matrix and Ultimate extension roadmap, [implementation status](docs/IMPLEMENTATION_STATUS.md) for verified versus partial behavior, [model card](docs/MODEL_CARD.md) for assumptions, and [Codex handoff](docs/CODEX_HANDOFF.md) for the next work package.

Please preserve old snapshots, keep financial logic outside LLM prompts, add independent test fixtures for numerical changes, and never claim Core stable without the six judge-proof release gates.

## Hackathon and attribution

Originally developed for **Clash of Commits 2026 · PS-FIN-02 — AI-Powered Startup Validation & Market Simulation Engine** (VIT Chennai).

- Event design materials and official slide artwork belong to their respective organizers.
- Financial forecasting, simulation and planning have prior art (e.g. LivePlan, Upmetrics, Idea Simulator); VentureTwin does not claim those techniques are novel.
- OpenStreetMap data (if used) is © OpenStreetMap contributors and subject to ODbL.
- Code is distributed under the [MIT License](LICENSE); organizer artwork, third-party datasets and assets retain their separate licenses.

**VentureTwin is an educational decision-support prototype, not financial, tax, legal or investment advice.**
