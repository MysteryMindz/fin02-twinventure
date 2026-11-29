"""Check a deployed judge demo using only the API's synthetic fixture.

Example: python scripts/verify_public_deploy.py https://venturetwin-demo.onrender.com/ --revision $(git rev-parse HEAD)
"""
from __future__ import annotations

import argparse
import hashlib
import http.cookiejar
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_JS_PATH = "services/api/app/static/app.js"


def committed_app_js(revision: str) -> bytes:
    """Read the release asset from Git, unaffected by Windows checkout line endings."""
    return subprocess.check_output(
        ["git", "show", f"{revision}:{APP_JS_PATH}"],
        cwd=ROOT,
        stderr=subprocess.DEVNULL,
    )


def browser():
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar)), jar


def fetch(opener, base: str, route: str, payload: dict | None = None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        base + route,
        data=data,
        headers={"Content-Type": "application/json"} if data is not None else {},
        method="POST" if data is not None else "GET",
    )
    try:
        with opener.open(request, timeout=45) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Public VentureTwin service root")
    parser.add_argument("--revision", required=True, help="Expected 40-character Git commit")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-fA-F]{40}", args.revision):
        parser.error("--revision must be a full 40-character Git commit")
    base = args.url.rstrip("/")
    owner, owner_cookies = browser()
    stranger, _ = browser()
    failures = []

    try:
        status, raw = fetch(owner, base, "/health")
        health = json.loads(raw) if status == 200 else {}
        revision = health.get("source_revision")
        if status != 200 or health.get("status") != "ok":
            failures.append("health endpoint did not return ready")
        if revision != args.revision.lower():
            failures.append(f"deployed revision {revision or 'unknown'} differs from expected {args.revision.lower()}")
        print(f"health={status} revision={revision or 'unknown'}")

        for route in ("/", "/advanced", "/docs"):
            page_status, _ = fetch(owner, base, route)
            print(f"{route}={page_status}")
            if page_status != 200:
                failures.append(f"{route} did not return 200")

        asset_status, asset = fetch(owner, base, "/static/app.js?verify=" + args.revision[:12])
        local_digest = hashlib.sha256(committed_app_js(args.revision)).hexdigest()
        remote_digest = hashlib.sha256(asset).hexdigest() if asset_status == 200 else None
        print(f"app_js_match={remote_digest == local_digest}")
        if remote_digest != local_digest:
            failures.append("served app.js differs from local release asset")

        demo_status, raw = fetch(owner, base, "/api/v1/demo")
        demo = json.loads(raw) if demo_status == 200 else {}
        if demo_status != 200 or demo.get("synthetic") is not True:
            failures.append("synthetic demo case unavailable")
        else:
            run_status, raw = fetch(owner, base, "/api/v1/simulation/run", {"case": demo["case"], "runs": 100})
            run = json.loads(raw) if run_status == 200 else {}
            if run_status != 200 or not run.get("run_id"):
                failures.append("synthetic saved run could not be created")
            else:
                route = "/api/v1/runs/" + run["run_id"]
                owner_status, _ = fetch(owner, base, route)
                stranger_status, _ = fetch(stranger, base, route)
                print(f"session_cookie={bool(owner_cookies)} owner_read={owner_status} stranger_read={stranger_status}")
                if not owner_cookies or owner_status != 200 or stranger_status != 404:
                    failures.append("saved-run creator-session isolation failed")

            challenge_status, raw = fetch(
                owner, base, "/api/v1/challenges",
                {"case": demo["case"], "grid_steps": 3, "runs": 100, "seed": 42},
            )
            challenge = json.loads(raw) if challenge_status == 200 else {}
            if challenge_status != 200 or not challenge.get("challenge_id"):
                failures.append("synthetic challenge could not be created")
            else:
                route = "/api/v1/challenges/" + challenge["challenge_id"] + "/replay"
                creator_status, _ = fetch(owner, base, route)
                other_status, _ = fetch(stranger, base, route)
                print(f"challenge_creator_replay={creator_status} challenge_stranger_replay={other_status}")
                if creator_status != 200 or other_status != 404:
                    failures.append("challenge creator-session isolation failed")
    except (OSError, ValueError, KeyError, TimeoutError, subprocess.CalledProcessError) as error:
        failures.append(f"external request failed: {type(error).__name__}: {error}")

    for failure in failures:
        print("FAIL:", failure)
    if failures:
        return 1
    print("PASS: deployed revision, assets, routes, synthetic run and challenge session isolation")
    return 0


if __name__ == "__main__":
    sys.exit(main())
