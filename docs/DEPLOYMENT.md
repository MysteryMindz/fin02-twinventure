# VentureTwin — public demo deployment runbook

## Verified service and current release check (30 November 2026)

The public service is [venturetwin-demo.onrender.com](https://venturetwin-demo.onrender.com/). On 30 November 2026, its `/health` revision and committed JavaScript matched `6d02901`; `/`, `/advanced` and `/docs` returned HTTP 200. A live synthetic Chrome journey completed the 10,000-path forecast, attack, rescue, evidence revision, proof verification and report. Separate sessions received HTTP 404 for the creator's saved run and challenge replay. These checks apply to that exact commit; repeat them for every new release. Use synthetic inputs only.

After deploying the latest `main`, compare `/health` `source_revision` with the deployed Git commit. The field is the validated 40-character `RENDER_GIT_COMMIT` supplied by Render; `null` means the revision cannot be established from this endpoint. Then rerun the cross-session saved-run check and the full judge journey before calling the live release verified.

From the repository root, run the synthetic external check after each deploy:

~~~powershell
$revision = git rev-parse HEAD
.\.venv\Scripts\python.exe scripts\verify_public_deploy.py https://venturetwin-demo.onrender.com/ --revision $revision
~~~

It checks the exact revision, served JavaScript against the Git blob (so Windows checkout line endings cannot cause a false mismatch), public routes, and whether separate sessions are denied access to synthetic saved runs and challenges. A failed check means the public release is not verified. The script does not establish business-model accuracy or production-grade authentication.

## Update the existing Render service

The submitted URL is already attached to the `venturetwin-demo` service. The repository-root [`render.yaml`](../render.yaml) describes its FastAPI runtime. Update **that existing service** from `main`; do not create another service or replace the submitted URL.

1. Open the existing `venturetwin-demo` service at https://dashboard.render.com/.
2. Deploy the latest tested `main` commit if automatic deployment has not started. Keep the existing Free plan and service URL.
3. Wait for Render's build and health check to succeed; then run the revision, asset and session check above.
4. Run the synthetic judge flow from a fresh browser at the submitted URL, including a phone-sized viewport. Do not rely on saved SQLite records surviving a restart.

### Environment and limits

| Setting | Purpose |
| --- | --- |
| `VENTURETWIN_DB=/tmp/venturetwin-demo.sqlite3` | Ephemeral per-instance SQLite storage; **cleared across restarts** |
| `VENTURETWIN_ENABLE_OVERPASS=0` | Avoids reliance on public geodata endpoints |
| `VENTURETWIN_PUBLIC_DEMO=1` | Marks the application for judge-facing non-sensitive demo use |
| `PYTHON_VERSION=3.12.8` | Uses a compatible Python version |

The merged public-mode code has best-effort browser-session record grants, size and rate limits, and a compute cap. These are **not** user authentication or durable multi-tenant isolation. It must accept **only synthetic or knowingly public, non-sensitive demo inputs**. Avoid exposing personal customer records, proprietary supplier pricing, unpublished business plans, credentials or secrets. The public service should not be described as production-ready.

### Persistence and demo reliability

The free instance has an ephemeral filesystem and may sleep. Saved challenges and evidence observations should be considered disposable, even if run IDs remain in the user's browser. A paid instance with an appropriately designed persistent database may be needed for durable multi-user storage, but adding a disk **does not replace** authentication and tenant isolation. For hackathon evaluation, seed or reset *synthetic* sample cases rather than relying on persisted records from an earlier session.

**Always have a local fallback**:

~~~powershell
cd C:\clashofcommits\fin02-twinventure
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start.ps1
~~~

The local app lives at http://127.0.0.1:8000/. If the hosted service is unavailable, demonstrate the offline synthetic fixture and explain the hosting limitation.

### Security checklist before wide release

- Add and verify IP-based request limiting, max request body sizes, sensible response timeouts and CPU concurrency bounds.
- Authenticate and isolate records before accepting real user data.
- Disable unneeded external provider calls and never commit API keys.
- Review dependencies, health check logs, request error behavior, accessibility and privacy.
- Load-test the public service within the provider's capacity and terms.
- Check that the `docs/FEATURE_STATUS.json` register matches any public marketing claims.

### If using Render manually instead of Blueprint

| Field | Value |
| --- | --- |
| Type | Web Service |
| Repository | `MysteryMindz/fin02-twinventure` |
| Root Directory | `services/api` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1` |
| Health Check | `/health` |
| Runtime | Python |

The URL above identifies an actual reachable service. Reachability alone does not establish that it runs the latest source or passes the public release checks.
