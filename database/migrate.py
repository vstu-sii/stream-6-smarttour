"""Миграция 001. Создать схему и заполнить единственный учебный маршрут."""
from pathlib import Path
import json
import sqlite3

def migrate(path):
    root = Path(__file__).resolve().parent
    with sqlite3.connect(path) as db:
        if db.execute("PRAGMA user_version").fetchone()[0] > 1:
            raise RuntimeError("Unknown schema")
        db.executescript((root / "schema.sql").read_text(encoding="utf8"))
        db.execute("INSERT OR IGNORE INTO route VALUES('AB','А','Б')")
        for c in json.loads((root.parent / 'data/cafes.json').read_text(encoding='utf8')):
            db.execute("INSERT OR IGNORE INTO cafe VALUES(?,?,?,?,?)",
                       (c['id'], c['name'], c['local'], c['opens'], c['closes']))
            db.execute("INSERT OR IGNORE INTO leg VALUES('AB',?,?,?)",
                       (c['id'], c['to'], c['from']))
    db.close()

if __name__ == '__main__':
    import sys
    migrate(sys.argv[1])
