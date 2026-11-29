"""Immutable, local offline persistence. Production adapter can replace SQLite."""
import sqlite3, json, os, uuid, datetime
from pathlib import Path
DB_PATH=Path(os.getenv('VENTURETWIN_DB',str(Path(__file__).resolve().parents[3]/'data'/'venturetwin.sqlite3')))

def connect():
    DB_PATH.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(DB_PATH,timeout=20)
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, created TEXT NOT NULL, record TEXT NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS revisions (id TEXT PRIMARY KEY, created TEXT NOT NULL, record TEXT NOT NULL)')
    return db

def save_run(record):
    ident=str(uuid.uuid4())
    with connect() as db:
        db.execute('INSERT INTO runs VALUES (?,?,?)',(ident,datetime.datetime.now(datetime.timezone.utc).isoformat(),json.dumps(record,sort_keys=True)))
    return ident

def get_run(ident):
    with connect() as db:row=db.execute('SELECT record FROM runs WHERE id=?',(ident,)).fetchone()
    return json.loads(row[0]) if row else None

def save_revision(record):
    ident=str(uuid.uuid4())
    with connect() as db:
        db.execute('INSERT INTO revisions VALUES (?,?,?)',(ident,datetime.datetime.now(datetime.timezone.utc).isoformat(),json.dumps(record,sort_keys=True)))
    return ident
