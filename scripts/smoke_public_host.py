"""HTTP smoke test for VentureTwin's Render-style public-demo startup.

Runs the real FastAPI/uvicorn server on localhost with the public-demo flag.
Uses only synthetic fixture data and a disposable SQLite database.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import http.cookiejar
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "services" / "api"

# A judge uses one browser session for challenge creation and replay.
# Preserve server-issued HttpOnly session cookies across HTTP requests.
DEMO_BROWSER = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
)


def request(base: str, route: str, payload: dict | None = None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        base + route,
        data=data,
        headers={"Content-Type": "application/json"},
        method="GET" if payload is None else "POST",
    )
    with DEMO_BROWSER.open(req, timeout=25) as response:
        raw = response.read()
        kind = response.headers.get("Content-Type", "")
        return response.status, json.loads(raw) if "application/json" in kind else raw.decode("utf-8")


def main() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory(prefix="venturetwin-host-", ignore_cleanup_errors=True) as tmp:
        env = dict(os.environ)
        env.update({
            "VENTURETWIN_PUBLIC_DEMO": "1",
            "VENTURETWIN_ENABLE_OVERPASS": "0",
            "VENTURETWIN_DB": str(Path(tmp) / "demo.sqlite3"),
        })
        # No shell execution, no network providers, no confidential inputs.
        proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app",
             "--host", "127.0.0.1", "--port", str(port), "--workers", "1",
             "--log-level", "warning"],
            cwd=API, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        try:
            ready = False
            for _ in range(80):
                if proc.poll() is not None:
                    error = proc.stderr.read().decode("utf-8", errors="replace")[-3000:]
                    raise RuntimeError("Uvicorn exited unexpectedly: " + error)
                try:
                    status, health = request(base, "/health")
                    if status == 200 and health["status"] == "ok":
                        ready = True
                        break
                except (urllib.error.URLError, TimeoutError):
                    time.sleep(0.2)
            if not ready:
                raise RuntimeError("Render-style Uvicorn startup did not become healthy.")

            for route, required in [("/", "VentureTwin"), ("/advanced", "Advanced"), ("/docs", "Swagger")]:
                status, html = request(base, route)
                assert status == 200 and required.lower() in html.lower(), route

            status, demo = request(base, "/api/v1/demo")
            assert status == 200 and demo["synthetic"] is True
            case = demo["case"]
            assert case["source_type"] == "synthetic"

            status, forecast = request(base, "/api/v1/finance/forecast", {"case": case})
            assert status == 200
            assert forecast["monthly"][0]["operating_profit"] == 14200

            status, scenario = request(base, "/api/v1/simulation/run",
                                       {"case": case, "seed": 42, "runs": 100})
            assert status == 200 and isinstance(scenario, dict)

            status, challenge = request(base, "/api/v1/challenges",
                                        {"case": case, "grid_steps": 3, "runs": 100, "seed": 42})
            assert status == 200 and challenge["challenge_id"]
            status, replay = request(base, f"/api/v1/challenges/{challenge['challenge_id']}/replay")
            assert status == 200 and replay["valid"]

            status, certificate = request(base, "/api/v1/proofs",
                                           {"case": case, "runs": 100, "seed": 42})
            assert status == 200
            status, verification = request(base, "/api/v1/proofs/verify",
                                            {"certificate": certificate})
            assert status == 200 and verification["valid"]

            status, report = request(base, "/api/v1/reports",
                                     {"case": case, "runs": 100, "seed": 42})
            assert status == 200 and "VentureTwin" in report
            print("PASS: Render-style public server health + / + /advanced + /docs")
            print("PASS: synthetic demo + finance + Monte Carlo + challenge + replay")
            print("PASS: proof verification + viability report; no external providers")
            return 0
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
