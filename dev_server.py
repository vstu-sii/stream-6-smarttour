"""Стенд ЛР 2. UI и API запускаются отдельными процессами."""
import json
import os
import sqlite3
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from database.migrate import migrate

DB = os.getenv('DB', 'demo.sqlite')
API = os.getenv('API', 'http://127.0.0.1:8801')

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send(self, code, body, mime='application/json'):
        self.send_response(code)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/health':
            return self.send(200, b'{"ok":true}')
        if self.server.ui and self.path == '/':
            return self.send(200, Path('frontend/prototype/index.html').read_bytes(), 'text/html')
        if self.path != '/data/cafes.json':
            return self.send(404, b'{}')
        if self.server.ui:
            try:
                with urllib.request.urlopen(API+self.path, timeout=3) as reply:
                    return self.send(200, reply.read())
            except OSError:
                return self.send(503, b'{}')
        with sqlite3.connect(DB) as db:
            rows = db.execute("SELECT id,name,local,opens,closes,walk_in,walk_out FROM cafe JOIN leg ON id=cafe_id WHERE route_id='AB'")
            data = [{'id':i,'name':n,'local':bool(l),'opens':o,'closes':c,'to':a,'from':b}
                    for i,n,l,o,c,a,b in rows]
        self.send(200, json.dumps(data).encode())

if __name__ == '__main__':
    ui = sys.argv[1] == 'ui'
    if not ui:
        migrate(DB)
    server = ThreadingHTTPServer((os.getenv('BIND','127.0.0.1'), 8800 if ui else 8801), Handler)
    server.ui = ui
    server.serve_forever()
