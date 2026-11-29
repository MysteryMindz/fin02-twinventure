"""Best-effort safeguards for the unauthenticated, disposable public demo.

Browser-session grants are not user authentication or tenant isolation.
Public-mode records are accessible only while their process-local grants survive.
"""
from __future__ import annotations

import os
import secrets
import sqlite3
import threading
import time
from collections import defaultdict, deque

from starlette.responses import JSONResponse

_WINDOW_SECONDS = 60.0
_MAX_POSTS_PER_WINDOW = 24
_MAX_BODY_BYTES = 512_000
_SESSION_TTL = 3600.0
_MAX_SESSIONS = 2048
_MAX_GLOBAL_POSTS_PER_WINDOW = 300
_MAX_HEAVY_PER_SESSION = 12
_MAX_GLOBAL_HEAVY = 80
_MAX_HEAVY_INFLIGHT = 2
_HEAVY_ENDPOINTS = (
    "/api/v1/simulation/run",
    "/api/v1/simulation/operations",
    "/api/v1/operations/attack",
    "/api/v1/operations/rescue",
    "/api/v1/operations/proofs",
    "/api/v1/operations/proofs/verify",
    "/api/v1/challenges",
    "/api/v1/rescue/search",
    "/api/v1/strategies/compare",
    "/api/v1/attack/find",
    "/api/v1/reports",
    "/api/v1/proofs",
    "/api/v1/proofs/verify",
    "/api/v1/evidence/priorities",
    "/api/v1/validation/missions",
    "/api/v1/copilot/ask",
)
_SESSION_COOKIE = "vt_demo_session"
_lock = threading.Lock()
_recent_requests: dict[str, deque[float]] = defaultdict(deque)
_global_requests: deque[float] = deque()
_recent_heavy: dict[str, deque[float]] = defaultdict(deque)
_global_heavy: deque[float] = deque()
_heavy_inflight = 0
# Token -> (expires_at, permitted record identifiers). No tokens are placed in URLs.
_demo_sessions: dict[str, tuple[float, set[str]]] = {}


def _is_heavy(method: str, path: str) -> bool:
    if method == "GET":
        return path.startswith("/api/v1/challenges/") and path.endswith("/replay")
    return method == "POST" and (
        path in _HEAVY_ENDPOINTS or path.startswith("/api/v1/challenges/")
    )


def _window_ok(queue: deque[float], now: float, ceiling: int) -> bool:
    while queue and now - queue[0] >= _WINDOW_SECONDS:
        queue.popleft()
    return len(queue) < ceiling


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
            return JSONResponse({"detail": "Request exceeds the public demo size limit."}, status_code=413)

    heavy = guarded_api and _is_heavy(request.method, request.url.path)
    heavy_slot = False
    if guarded_api and (request.method == "POST" or heavy):
        # Socket peer is often the reverse proxy, not the visitor. Tokens are
        # opaque cookies, backed by a global ceiling against cookie rotation.
        now = time.monotonic()
        global _heavy_inflight
        with _lock:
            session_queue = _recent_requests[token]
            if request.method == "POST" and (
                not _window_ok(session_queue, now, _MAX_POSTS_PER_WINDOW)
                or not _window_ok(_global_requests, now, _MAX_GLOBAL_POSTS_PER_WINDOW)
            ):
                return JSONResponse(
                    {"detail": "Public demo request limit reached; retry after one minute."},
                    status_code=429, headers={"Retry-After": "60"},
                )
            if heavy:
                heavy_queue = _recent_heavy[token]
                if (
                    not _window_ok(heavy_queue, now, _MAX_HEAVY_PER_SESSION)
                    or not _window_ok(_global_heavy, now, _MAX_GLOBAL_HEAVY)
                ):
                    return JSONResponse(
                        {"detail": "Public demo compute budget reached; retry after one minute."},
                        status_code=429, headers={"Retry-After": "60"},
                    )
                if _heavy_inflight >= _MAX_HEAVY_INFLIGHT:
                    return JSONResponse(
                        {"detail": "Public demo is processing other requests; retry shortly."},
                        status_code=503, headers={"Retry-After": "3"},
                    )
            if request.method == "POST":
                session_queue.append(now)
                _global_requests.append(now)
            if heavy:
                heavy_queue.append(now)
                _global_heavy.append(now)
                _heavy_inflight += 1
                heavy_slot = True
            # Prune old, now-unrecognized session rate buckets periodically.
            if len(_recent_requests) > _MAX_SESSIONS * 2:
                for key in list(_recent_requests):
                    if key not in _demo_sessions:
                        del _recent_requests[key]
            if len(_recent_heavy) > _MAX_SESSIONS * 2:
                for key in list(_recent_heavy):
                    if key not in _demo_sessions:
                        del _recent_heavy[key]
    try:
        if request.method == "POST" and guarded_api:
            payload = bytearray()
            async for chunk in request.stream():
                if len(payload) + len(chunk) > _MAX_BODY_BYTES:
                    return JSONResponse(
                        {"detail": "Request exceeds the public demo size limit."},
                        status_code=413,
                    )
                payload.extend(chunk)
            request._body = bytes(payload)
        try:
            response = await call_next(request)
        except sqlite3.Error:
            # Never expose an SQLite path, SQL statement or exception to judges.
            response = JSONResponse(
                {"detail": "Demo storage is temporarily unavailable; retry shortly."},
                status_code=503, headers={"Retry-After": "5"},
            )
    finally:
        if heavy_slot:
            with _lock:
                _heavy_inflight -= 1
    if guarded_api:
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
    if new_cookie and token is not None:
        host = request.url.hostname
        secure = request.url.scheme == "https" or host not in {"localhost", "127.0.0.1", "testserver"}
        response.set_cookie(
            _SESSION_COOKIE, token, max_age=int(_SESSION_TTL), httponly=True,
            samesite="lax", secure=secure, path="/",
        )
    return response
