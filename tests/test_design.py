import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from database.migrate import migrate
from smart_tour import recommend, ROOT

class Design(unittest.TestCase):
    def test_golden(self):
        rows=json.loads((ROOT/'docs/quality/golden-dataset/lab2.json').read_text(encoding='utf8'))
        self.assertEqual(len(rows),48)
        self.assertEqual(len({(r['departure'],r['deadline'],r['priority']) for r in rows}),48)
        self.assertEqual({r['uc'] for r in rows},{f'UC{i}' for i in range(1,6)})
        for r in rows:
            with self.subTest(case=r):
                try:
                    c=recommend(r['departure'],r['deadline'],r['priority'])
                    result=c.id if c else None
                except ValueError:
                    result='invalid'
                self.assertEqual(result,r['expected'])

    def test_migration(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'case.db'
            migrate(path)
            migrate(path)
            db=sqlite3.connect(path)
            try:
                self.assertEqual(db.execute('SELECT count(*) FROM leg').fetchone()[0],3)
                self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
            finally:
                db.close()
