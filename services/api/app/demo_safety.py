"""Best-effort safeguards for an unauthenticated, synthetic-data public demo.

Not an authentication layer, tenant isolation or production abuse-prevention system.
Enabled only when VENTURETWIN_PUBLIC_DEMO=1.
"""
from __future__ import annotations

import os
import threading
import time
from collections import defaultdict, deque

from starlette.responses import JSONResponse

_WINDOW_SECONDS = 60.0
_MAX_POSTS_PER_WINDOW = 24
_MAX_BODY_BYTES = 512_000
_lock = threading.Lock()
_recent_requests: dict[str, deque[float]] = defaultdict(deque)


async def demo_guard(request, call_next):
    if os.getenv("VENTURETWIN_PUBLIC_DEMO", "0").strip() != "1":
        return await call_next(request)

    if request.method not in {"GET", "HEAD", "POST"}:
        return JSONResponse({"detail": "Read-only demo methods are permitted, plus POST simulation requests."}, status_code=405)

    if request.method != "POST" or not request.url.path.startswith("/api/"):
        return await call_next(request)

    try:
        size = int(request.headers.get("content-length", "0"))
    except (TypeError, ValueError):
        return JSONResponse({"detail": "Invalid request length."}, status_code=400)
    if size > _MAX_BODY_BYTES:
        return JSONResponse({"detail": "Request exceeds the public demo size limit."}, status_code=413)

    # This is a light per-worker safeguard. Reverse-proxy rate limiting and
    # authenticated per-user quotas are required for wider public release.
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
    # Enforce actual streamed byte count, not just Content-Length. Chunked
    # requests may omit that header; buffering stops immediately at the cap.
    payload = bytearray()
    async for chunk in request.stream():
        if len(payload) + len(chunk) > _MAX_BODY_BYTES:
            return JSONResponse(
                {"detail": "Request exceeds the public demo size limit."},
                status_code=413,
            )
        payload.extend(chunk)
    request._body = bytes(payload)
    return await call_next(request)