"""Tiny SQLite document store. One table per collection, JSON documents."""
import json, os, sqlite3, threading, uuid
from datetime import datetime

DB = os.environ.get("AYUVERSE_DB", os.path.join(os.path.dirname(__file__), "..", "..", "data", "ayuverse.db"))
_lock = threading.Lock()
COLS = ["patients", "courses", "doses", "checkins", "alerts", "messages", "meals", "records", "adrs", "events"]

def conn():
    c = sqlite3.connect(DB, check_same_thread=False)
    for t in COLS:
        c.execute(f"create table if not exists {t} (id text primary key, course text, doc text)")
    return c

_C = None
def db():
    global _C
    if _C is None: _C = conn()
    return _C

def now(): return datetime.now().isoformat(timespec="seconds")

def put(col, doc):
    doc.setdefault("id", uuid.uuid4().hex[:12])
    with _lock:
        db().execute(f"insert or replace into {col} values (?,?,?)", (doc["id"], doc.get("course", ""), json.dumps(doc, ensure_ascii=False)))
        db().commit()
    return doc

def get(col, id):
    r = db().execute(f"select doc from {col} where id=?", (id,)).fetchone()
    return json.loads(r[0]) if r else None

def where(col, course=None):
    q = f"select doc from {col}" + (" where course=?" if course else "")
    rows = db().execute(q, (course,) if course else ()).fetchall()
    return [json.loads(r[0]) for r in rows]

def reset():
    with _lock:
        for t in COLS: db().execute(f"delete from {t}")
        db().commit()

def log(course, kind, detail=None):
    return put("events", {"course": course, "kind": kind, "detail": detail or {}, "at": now()})
