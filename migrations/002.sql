CREATE TABLE IF NOT EXISTS result (
 id TEXT PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
 status TEXT NOT NULL, cafe_id TEXT REFERENCES cafe(id), arrival TEXT, reason TEXT
);
CREATE TABLE IF NOT EXISTS trace (
 id INTEGER PRIMARY KEY, request_id TEXT, operation TEXT, model TEXT,
 duration_ms REAL, input_tokens INTEGER, output_tokens INTEGER,
 prompt TEXT, response TEXT, status TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
PRAGMA user_version=2;
