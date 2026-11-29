# VentureTwin compact continuation

Repository: C:\clashofcommits\fin02-twinventure. Public URL: https://venturetwin-demo.onrender.com/ (must remain unchanged). Submitted PPT is locked: never edit/resubmit. Product is Core alpha, not core-stable; never invent real-world validation or promise judge scores.

## Working baseline

Main judge flow: idea/wizard -> finance/10k Monte Carlo -> bounded attack/autopsy -> rescue -> synthetic pilot revision -> receipt/replay/report. Operational settings persist in vt-operations-plan and Financial Twin can explicitly compare cash timing and export an input/shock/digest/monthly report. The operational model is versioned separately from Core. Read current Git HEAD and /health rather than trusting any historical SHA in docs. The new operational stochastic/stress/rescue/proof journey must pass scripts/browser_operations_journey.cjs before release.

## Efficient execution

One narrow end-to-end feature per cycle. Prefer one agent; at most one GPT-6 Luna low worker for mechanical implementation, with coordinator review. No broad re-audits, duplicate research, or repeated status polling. Run affected checks, all backend tests as repository gate, one full judge browser flow, commit/push, deploy same Render service, verify exact live revision and one live feature flow. Stop expanding if a release fails; repair or revert within authorized scope. A fresh chat does not reset account limits.

## Verification commands

PowerShell repo root; backend venv is .venv\Scripts\python.exe. Pytest: from services/api run ..\..\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider with a fresh --basetemp if needed. Sandboxed pytest temp paths can fail: escalation has been necessary. Numeric checks: python scripts/benchmark_core.py. Browser scripts use VT_PUPPETEER_MODULE=C:\Users\PRK\AppData\Local\npm-cache\_npx\4b4c857f6efdfb61\node_modules\puppeteer and VT_BASE_URL (local or submitted URL). scripts/browser_live_judge.cjs verifies main flow; browser_operations_bridge.cjs verifies settings/comparison/report. Run public heavy flows serially due rate/concurrency limits. All test data synthetic.

## Deployment

GitHub origin MysteryMindz/fin02-twinventure, main. Existing Render service srv-dc635aijnfac73dh72lg, dashboard https://dashboard.render.com/web/srv-dc635aijnfac73dh72lg . Signed-in user Chrome tab has dashboard; use existing controls Manual Deploy -> Deploy latest commit. Do not provision/upgrade. Verify scripts/verify_public_deploy.py URL --revision <full SHA>, then live browser flow. Free instance sleeps and /tmp SQLite history may reset on restart; disclose rather than pretend production durability.

## Preserve

Unrelated existing dirty docs/benchmark_results.json generated timing and scripts/start.sh file-mode diff: do not stage/reset. No PPT/video work. Do not replace static FastAPI UI with unverified Next scaffold. No new paid providers/credentials/infra. Numerical outputs stay in typed Python.

## Remaining priorities

Choose ONE actual unmet requirement from plan.md/FEATURE_STATUS after inspecting existing code. Prefer a bounded user outcome; don't merely relabel partial items done. Operational and Core models remain separate. Real market/source authentication, representative customer validation, calibration against actuals and full production security remain open. The presence of a button or a passing synthetic test does not establish those outcomes.
