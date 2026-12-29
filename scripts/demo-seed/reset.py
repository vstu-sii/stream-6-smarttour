"""Rebuild only the isolated demonstration database. Stop the demo server first."""
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from database.migrate import migrate

target = root / "demo-day.sqlite"
if target.is_symlink() or any(Path(str(target)+x).exists() for x in ("-wal","-shm","-journal")):
    raise SystemExit("Stop the demo and check the database path.")
with tempfile.TemporaryDirectory(dir=root) as folder:
    tmp = Path(folder) / "demo.sqlite"
    migrate(tmp)
    with sqlite3.connect(tmp) as db:
        rows = db.execute("SELECT name, opens, closes, walk_in, walk_out FROM cafe JOIN leg ON cafe.id=leg.cafe_id").fetchall()
        assert len(rows) == 3 and db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    db.close()
    os.replace(tmp, target)
print(target, rows)
