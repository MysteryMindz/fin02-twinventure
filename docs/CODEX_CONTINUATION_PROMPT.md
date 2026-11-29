# Paste this to Codex after opening `C:\clashofcommits\fin02-twinventure`

Continue implementing VentureTwin FIN-02 from the current **Core alpha 0.2.0**, rather than generating a new project or replacing the working application.

1. Read `AGENTS.md`, `docs/CODEX_HANDOFF.md`, `docs/IMPLEMENTATION_STATUS.md`, `docs/FEATURE_STATUS.json`, then the complete `plan.md`.
2. Inspect the Git branch and working tree. Preserve the `core-alpha-0.1.0` tag and do not overwrite unrelated user files. The repository exists and may be PUBLIC. Check the `feat/venturetwin-core-alpha-0-2` development branch and PR. Do not overwrite main or user work; ensure all source files landed before continuing. Never push to an unrelated repository.
3. Run `scripts/tests.ps1` and `scripts/start.ps1`; verify the real offline browser UI at `http://127.0.0.1:8000/` (FastAPI serves it), and perform a new end-to-end interaction test. The optional Next.js source is not yet build-verified; keep the current UI working while improving it.
4. Continue the **remaining Core C01–C29 acceptance gates** in dependency order. Prioritize provenance-aware real competitor research, customer validation, correct financial and working-capital modeling, operational stock/staff lead times, rescue optimization constraints, a tool-grounded AI assistant, evidence-versioned revisions, robust benchmark/evaluation, accessibility and security. Do not market model-conditional shortfall frequency as calibrated chance of startup failure.
5. Refactor or improve existing code freely when needed; add regression/property-based tests, verify mathematical invariants, update the status register and documentation on each milestone. Keep the synthetic demo fixture reproducible and the organizer's eight-slide template.
6. Only after Core is fully tested and tagged `core-stable`, proceed with Ultimate extension work. The entire Core must continue to run independently.
7. Commit in logically grouped, reviewable increments. Summarize exactly what was changed, what was tested, what remains, and any external API/dependency limitations. Never claim a successful GitHub push or deployment without verification.

My local path is `C:\clashofcommits\fin02-twinventure`. Do not restart planning. Inspect and execute the next build steps.

Begin by reviewing Advanced Core Lab at `/advanced`; complete and verify browser smoke, then integrate the cash timing sidecar with stochastic scenarios while preserving original fixture behavior.
