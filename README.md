# VentureTwin — Startup Decision War Room

**Clash of Commits · PS-FIN-02 · Core implementation alpha 0.2.0**

> **Build status:** The Python financial/simulation backend and the **dependency-free, FastAPI-served browser interface** are working and independently smoke-tested. This is **NOT** a finished Core stable release and contains unverified market assumptions. Do not claim it predicts startup success or reproduces real customer behavior.

The project implements **the PS fundamentals first**—business idea and customer hypotheses, cost and pricing models, revenue/profit/break-even and simplified cash flow, bounded operational capacity, six what-if parameters, favorable/base/downside scenarios, seeded Monte Carlo paths, explicit risks, model-tested interventions and an interactive dashboard. The War Room layers adversarial stress search, autopsy, cost-aware rescue, reverse target solving, evidence import, and reproducible proof on top.

## Windows quick start — target folder

Your working directory is **`C:\clashofcommits\fin02-twinventure`**. If starting from the delivered ZIP, extract it into `C:\clashofcommits` **only after confirming the target folder is empty or you have backed up its contents**. The archive contains a `fin02-twinventure` root folder (and may include `.git` history).

In PowerShell:

```powershell
cd C:\clashofcommits\fin02-twinventure
.\scripts\setup.ps1
.\scripts\start.ps1
```

Open **http://127.0.0.1:8000/** for the original War Room and **http://127.0.0.1:8000/advanced** for the new Evidence, Operations, Decision Assistant and Benchmarks workspace. API explorer: **http://127.0.0.1:8000/docs**. No Node packages, cloud account, or LLM key are necessary for this working offline demo.

The Market Battlefield stays offline by default. For one optional category-filtered OpenStreetMap lookup, set `VENTURETWIN_ENABLE_OVERPASS=1` before starting the server and select a supported category and coordinates in the UI. Public Overpass availability is not guaranteed; timeout or incomplete coverage is shown as unavailable. Listings are context, not measured competition, footfall or demand. Attribute displayed data to [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL.

Startup Studio can combine up to eight founder-supplied customer segments into a bottom-up demand hypothesis. Reach, conversion and order frequency are explicitly labeled assumptions. Applying the estimate saves those typed segment inputs with the case, so the report and proof receipt can show what drove daily orders; a later manual demand edit or pilot update replaces that basis. This does not establish actual customer demand.

If script execution is restricted, run `powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1` and similarly `start.ps1` (only after reviewing these local scripts).

### Tests

```powershell
.\scripts\tests.ps1
```

To run the **optional Next.js source scaffold** after installing Node 22+ and allowing npm registry access:

```powershell
cd apps\web
npm install
$env:NEXT_PUBLIC_API_URL = 'http://127.0.0.1:8000'
npm run dev
```

**Important:** The Next.js scaffold was authored but **its npm install/build did not complete in the authoring container because registry access timed out**. The dependency-free `/` web app is the **tested primary frontend**. Verify and repair the Next.js build before making it the release UI.

### macOS/Linux

```bash
bash scripts/start.sh
# http://127.0.0.1:8000/
```

## Verification snapshot

- Backend tests and independent synthetic fixture checks: see `docs/IMPLEMENTATION_STATUS.md` and `docs/benchmark_results.json`.
- Browser interaction test captures: `docs/screenshots/` (all figures and observations are synthetic).
- Financial fixture: capital ₹4,00,000, setup ₹2,50,000, price ₹120, variable cost ₹50, 60 daily orders, 26 operating days, fixed+marketing ₹95,000. Month-1 operating profit **₹14,200**, break-even **53 daily whole orders**, 25% demand-shock profit **−₹13,100/month**, cash shortfall **month 12** if the shock persists.

## Architecture

```text
User (working offline web UI at /)
    ↓ HTTP same origin
FastAPI + Pydantic
    ├─ idea draft (offline rules; optional configured external LLM)
    ├─ finance & capacity constraints (deterministic)
    ├─ NumPy Monte Carlo + paired shock comparisons
    ├─ bounded adversarial search + formula autopsy + reverse solver
    ├─ rescue candidate generator + evidence-priority rules
    ├─ pilot CSV preview and Gamma-Poisson assumption update
    └─ hashed decision certificate and model replay
    ↓
SQLite immutable runs/evidence-revision snapshots, local offline
    ├─ manually sourced competitor/evidence ledger with source and unit checks
    ├─ separate inventory/credit/receivables cash-timing sidecar
    ├─ restricted financial decision assistant invoking actual Python tools
    └─ expanded provenance-aware reporting

Next.js/TypeScript UI source exists at apps/web (not yet build-verified)
```

**Trust boundary:** An LLM can draft unverified hypotheses; it **never performs financial calculations** or marks market data as verified. Without configured external data sources, competitor information remains unavailable. Conditional model frequencies are not empirically calibrated probabilities.

## GitHub

Connected GitHub account: **`MysteryMindz`**. The authoring environment could read its repository list but **could not create a new repository or write to your Windows filesystem**. The GitHub repository now exists. Verify the current branch/PR in GitHub before assuming source synchronization has completed; the original remote main initially contained only a starter README.

Create **a new EMPTY repo** `MysteryMindz/fin02-twinventure` at https://github.com/new, then run:

```powershell
cd C:\clashofcommits\fin02-twinventure
.\scripts\push-to-github.ps1
```

Or, if GitHub CLI is authenticated:

```powershell
gh repo create MysteryMindz/fin02-twinventure --private --source . --remote origin --push
```

**Do not overwrite any existing unrelated repository.** The git-ready archive contains initial local history and an `core-alpha-0.1.0` tag; do not confuse this with the future `core-stable` tag, which requires all release gates to pass.

## Codex handoff

Start Codex in `C:\clashofcommits\fin02-twinventure`. Read `AGENTS.md` then `docs/CODEX_HANDOFF.md` then `docs/IMPLEMENTATION_STATUS.md` then `plan.md`. Continue the open priority work, but feel free to refactor existing code, add tests, and change designs. Follow the spec's Core-first acceptance gates. Do not mark the 29 Core capabilities complete prematurely.

## Documents

- `plan.md`: full Core + Ultimate master implementation plan, **Core first**.
- `AGENTS.md`: durable engineering rules for Codex and teammates.
- `docs/CODEX_HANDOFF.md`: exact continuation queue and known blockers.
- `docs/CODEX_CONTINUATION_PROMPT.md`: ready-to-paste prompt for Codex in the local directory.
- `docs/BUILD_VERIFICATION.md`: which tests and browser interactions were actually executed.
- `docs/IMPLEMENTATION_STATUS.md`: tested versus planned feature status.
- `docs/MODEL_CARD.md`: equations, limitations, evidence/trust boundaries.
- `docs/JUDGE_DEMO.md`: real live challenge and fallback narrative.
- `docs/VentureTwin_Core_8_Slides.pptx`, `docs/VentureTwin_Ultimate_8_Slides.pptx`: organizer-template proposal decks; must be updated with actual implementation screenshots and verified results before submission.

## Licensing and financial caution

Code: MIT (see LICENSE). Slide template and its original artwork are third-party organizer assets and are **not** relicensed under MIT. APIs, datasets and model weights have their own terms. This project is decision-support software and does not give investment, tax or legal advice.

## Core Alpha 0.2.0 additions

- `/advanced`: real working-capital, supplier lead/credit, stockout, evidence ledger, source-aware competitor, and restricted decision assistant UI. Inputs and output are labeled conditional on assumptions.
- `POST /api/v1/finance/working-capital`: separate deterministic inventory/payment-timing projection with limitations; **not yet included in Monte Carlo simulations**.
- `POST /api/v1/market/evidence-review`: founder-entered sourced competitor comparisons, conflicting data detection and coverage ledger hash. No external source authenticity implied.
- `POST /api/v1/evidence/apply-record`: explicit unit-checked observed-record update, preserved version and source digest.
- `POST /api/v1/copilot/ask`: deterministic restricted tool router (not a broad autonomous LLM).
- `/api/v1/reports`: expanded month-by-month and conditional uncertainty report with optional market and operations evidence sections.
- 29 backend tests and 6 independent synthetic checks verified in authoring environment. Advanced Chromium smoke test did not finish and is not marked passed.

**Security note:** Current GitHub repository was observed as **public**. Do not push proprietary data, customer transactions, credentials or real private pilot CSVs.
