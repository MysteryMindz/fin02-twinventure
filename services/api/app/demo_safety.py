"""Best-effort safeguards for the unauthenticated, disposable public demo.

Browser-session grants are not user authentication or tenant isolation.
Public-mode records are accessible only while their process-local grants survive.
"""
from __future__ import annotations

import os
import secrets
import threading
import time
from collections import defaultdict, deque

from starlette.responses import JSONResponse

_WINDOW_SECONDS = 60.0
_MAX_POSTS_PER_WINDOW = 24
_MAX_BODY_BYTES = 512_000
_SESSION_TTL = 3600.0
_MAX_SESSIONS = 2048
_SESSION_COOKIE = "vt_demo_session"
_lock = threading.Lock()
_recent_requests: dict[str, deque[float]] = defaultdict(deque)
# Token -> (expires_at, permitted record identifiers). No tokens are placed in URLs.
_demo_sessions: dict[str, tuple[float, set[str]]] = {}


def public_mode() -> bool:
    return os.getenv("VENTURETWIN_PUBLIC_DEMO", "0").strip() == "1"


def _session_for_request(request) -> tuple[str, bool]:
    """Reuse a live cookie token or issue a new unguessable, process-local token."""
    now = time.monotonic()
    cookie = request.cookies.get(_SESSION_COOKIE)
    with _lock:
        if cookie in _demo_sessions:
            expires, grants = _demo_sessions[cookie]
            if expires > now:
                _demo_sessions[cookie] = (now + _SESSION_TTL, grants)
                return cookie, False
            del _demo_sessions[cookie]
        # Bound anonymous-session memory; expired sessions may be discarded.
        for token, (expires, _) in list(_demo_sessions.items()):
            if expires <= now:
                del _demo_sessions[token]
        while len(_demo_sessions) >= _MAX_SESSIONS:
            del _demo_sessions[next(iter(_demo_sessions))]
        token = secrets.token_urlsafe(32)
        _demo_sessions[token] = (now + _SESSION_TTL, set())
        return token, True


def grant_record(request, kind: str, ident: str) -> None:
    """Grant creator-only access; local development remains unchanged."""
    if not public_mode():
        return
    token = getattr(request.state, "demo_session_token", None)
    now = time.monotonic()
    with _lock:
        state = _demo_sessions.get(token)
        if state and state[0] > now:
            state[1].add(f"{kind}:{ident}")


def can_read_record(request, kind: str, ident: str) -> bool:
    if not public_mode():
        return True
    token = getattr(request.state, "demo_session_token", None)
    now = time.monotonic()
    with _lock:
        state = _demo_sessions.get(token)
        return bool(state and state[0] > now and f"{kind}:{ident}" in state[1])


async def demo_guard(request, call_next):
    if not public_mode():
        return await call_next(request)

    if request.method not in {"GET", "HEAD", "POST"}:
        return JSONResponse(
            {"detail": "Public demo permits GET, HEAD and POST only."}, status_code=405
        )

    # Do not allocate sessions for health checks or static asset requests.
    browser_route = request.url.path in {"/", "/advanced"}
    guarded_api = request.url.path.startswith("/api/")
    token = None
    new_cookie = False
    if browser_route or guarded_api:
        token, new_cookie = _session_for_request(request)
        request.state.demo_session_token = token

    if request.method == "POST" and guarded_api:
        try:
            size = int(request.headers.get("content-length", "0"))
        except (TypeError, ValueError):
            return JSONResponse({"detail": "Invalid request length."}, status_code=400)
        if size < 0:
            return JSONResponse({"detail": "Invalid request length."}, status_code=400)
        if size > _MAX_BODY_BYTES:
            return JSONResponse(
                {"detail": "Request exceeds the public demo size limit."}, status_code=413
            )

        # Per-process/per-peer, not a distributed or proxy-authenticated IP quota.
        peer = request.client.host if request.client else "anonymous"
        now = time.monotonic()
        with _lock:
            queue = _recent_requests[peer]
            while queue and now - queue[0] >= _WINDOW_SECONDS:
                queue.popleft()
            if len(queue) >= _MAX_POSTS_PER_WINDOW:
                return JSONResponse(
                    {"detail": "Public demo request limit reached; retry after one minute."},
                    status_code=429,
                    headers={"Retry-After": "60"},
                )
            queue.append(now)
            if len(_recent_requests) > 2000:
                for ip in list(_recent_requests)[:500]:
                    if ip != peer:
                        del _recent_requests[ip]

        # Protect chunked streams with no Content-Length; stop buffering at cap.
        payload = bytearray()
        async for chunk in request.stream():
            if len(payload) + len(chunk) > _MAX_BODY_BYTES:
                return JSONResponse(
                    {"detail": "Request exceeds the public demo size limit."},
                    status_code=413,
                )
            payload.extend(chunk)
        request._body = bytes(payload)

    response = await call_next(request)
    if guarded_api:
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
    if new_cookie and token is not None:
        # Only permit insecure cookies for localhost/in-process smoke tests.
        host = request.url.hostname
        secure = request.url.scheme == "https" or host not in {"localhost", "127.0.0.1", "testserver"}
        response.set_cookie(
            _SESSION_COOKIE, token, max_age=int(_SESSION_TTL), httponly=True,
            samesite="lax", secure=secure, path="/",
        )
    return response
