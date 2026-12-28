import os
import sqlite3
from contextlib import contextmanager, closing
from pathlib import Path
from database.migrate import migrate

PATH = Path(os.getenv("SMART_DB", "demo.sqlite"))
ROOT = Path(__file__).resolve().parents[2]

@contextmanager
def connection():
    with closing(sqlite3.connect(PATH, timeout=5)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.row_factory = sqlite3.Row
        with db:
            yield db

def init():
    with connection() as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
    if version < 2:
        migrate(PATH)
    if version > 2:
        raise RuntimeError("Unknown schema")
    with connection() as db:
        db.executescript((ROOT/"migrations/002.sql").read_text(encoding="utf8"))

    with connection() as db:
        db.executescript((ROOT/"migrations/004.sql").read_text(encoding="utf8"))

def catalog():
    with connection() as db:
        return [dict(row) for row in db.execute("""SELECT id,name,local,opens,closes,
            walk_in AS "to", walk_out AS "from" FROM cafe JOIN leg
            ON cafe.id=leg.cafe_id WHERE route_id='AB'""")]

def save(uid, result):
    with connection() as db:
        db.execute("INSERT INTO result(id,status,cafe_id,arrival,reason) VALUES(?,?,?,?,?)",
                   (uid,result["status"],result.get("cafeId"),result.get("arrival"),result["reason"]))
