"""Локальный просмотр журнала, без сетевого доступа."""
import html
import sys
import sqlite3
from pathlib import Path
from backend.models.store import connection

with connection() as db:
    rows=db.execute("SELECT * FROM trace ORDER BY id DESC LIMIT 200").fetchall()
out=Path(sys.argv[1] if len(sys.argv)>1 else 'traces.html')
if not rows:
    raise SystemExit('Нет трасс')
def cells(values):
    return '<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in values)+'</tr>'
out.write_text('<meta charset=utf-8><title>Смарт Тур · Трассы</title><style>body{font:15px system-ui}td{padding:10px;border-bottom:1px solid #ddd;max-width:350px;overflow-wrap:anywhere}tr:first-child{background:#d6ee87}</style><h1>Смарт Тур · Последние вызовы</h1><table>'+cells(rows[0].keys())+''.join(cells(r) for r in rows)+'</table>',encoding='utf8')
