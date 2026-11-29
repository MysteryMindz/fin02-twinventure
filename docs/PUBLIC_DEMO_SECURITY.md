# Public demo safety boundaries (29 November 2026)

This is an **unauthenticated, synthetic-only judge demonstration**, not a secure multi-tenant application.

## Tested controls on `feat/public-safety`

With `VENTURETWIN_PUBLIC_DEMO=1`, middleware rejects HTTP methods other than GET, HEAD and POST; rejects API POST bodies over 512,000 bytes even when streamed without Content-Length; and implements a process-local limit of 24 API POSTs per 60 seconds per socket peer. Invalid/missing/negative content-length values are handled safely. Clients receive JSON 413, 429 (with Retry-After), or 405 errors where applicable. Public API responses carry `Cache-Control: no-store` and `X-Content-Type-Options: nosniff`.

A cryptographically random HttpOnly, SameSite=Lax browser cookie is issued for demo UI/API requests. The server holds a short-lived, per-process record-access grant for each browser session, with a one-hour sliding expiration and a capped session registry. Cookies use Secure for HTTPS/public-host use. **Session grants, not record UUIDs or case fingerprints, govern reads.** The creating session can retrieve its saved simulation and challenge; other sessions receive 404 for their run export, challenge export and challenge replay. Validation observation listings expose only observations created under the same live session, even if another user submits identical case inputs.

When `VENTURETWIN_PUBLIC_DEMO` is unset/0, local development retains previous shared-DB behavior. This is a compatibility choice, **not a privacy guarantee for local deployments**.

## Major remaining risks

- **Not authentication.** Whoever obtains the session cookie obtains its grants. No accounts, authorization roles, CSRF token, or real tenant boundary. The browser's cookie is not an identity.
- **Process-local ownership.** A restart, extra worker or instance clears grants; previous records become inaccessible (fail closed) although rows may remain in SQLite. Browser sessions do not persist across workers. Render is configured for a single worker. Records remain disposable, not durable storage.
- **Shared, unauthenticated writes.** Anyone can invoke expensive computation and submit synthetic-looking data. There is no per-account billing, user quota or trustworthy proof that data is synthetic. Do not enter real customers, private plans or secrets.
- **Rate limit is best-effort.** The socket peer is commonly Render's reverse proxy, not the actual visitor; forwarding headers are intentionally not trusted without a verified trusted-proxy configuration. This can unfairly rate-limit all judges behind one proxy, and cannot resist distributed request flooding. Use edge/proxy rate limits and concurrency/time budgets before wider release.
- **CPU/memory DoS remains possible.** Existing Pydantic constraints bound simulations and optimization requests, but one expensive request still consumes a synchronous worker. No OS-level CPU quota, durable distributed limiter or separate job queue is installed. Keep judge traffic modest.
- **SQLite on Render free is ephemeral.** Sleep/redeployment/reset can lose all records. There is no DB migration/backup or multi-instance coordination. `/health` checks process status, not actual database writeability.
- **Public proof verification receives caller-provided certificate payloads.** SHA-256 verifies internal integrity/recomputation, not source authenticity or user ownership. Reports may reproduce user-submitted strings; do not share outputs containing sensitive data.
- **No production pen-test, security certification or traffic load test.** Host/proxy behavior, timeout handling, secret/log redaction and multi-browser production deployment remain to be verified with the actual Render URL.

## Verification and ops

Targeted regression: `python -m pytest -q tests/test_public_record_isolation.py tests/test_demo_safety.py` (9 passed). Full backend suite (with `feat/public-safety` changes): 67 passed. Real localhost uvicorn smoke at `127.0.0.1:8766`: `python tests/smoke_public_demo.py` checked /health, /, /advanced, /docs, finance forecast, 10,000-path simulation, creator/stranger saved-run access, challenge exact replay and cross-session rejection, proof verification, pilot update, report, and computational workload rejection. This was **local hosted-style HTTP**, not evidence that Render is live.

Deployment settings were reviewed; this work does not alter `render.yaml`, the Render service, the hosting plan, `main`, or the frontend.

**Judge guidance:** Use only the clearly labeled synthetic fixture, avoid sensitive user entries, and open the experience in one stable browser session. After process restart, create new synthetic runs/challenges rather than relying on old saved URLs.
