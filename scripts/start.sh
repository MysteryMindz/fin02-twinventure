#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ ! -d .venv ]]; then python3 -m venv .venv; fi
"$ROOT/.venv/bin/python" -m pip install -r services/api/requirements.txt
VENTURETWIN_DB="$ROOT/data/venturetwin.sqlite3" "$ROOT/.venv/bin/python" -m uvicorn app.main:app --app-dir services/api --host 127.0.0.1 --port 8000
