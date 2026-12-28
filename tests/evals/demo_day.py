"""Run the four stage cases twice, without a warm cache, then check recovery."""
import asyncio
import json
import os
import tempfile
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

CASES = [
    ("Выхожу в 12:00, прибыть до 13:00, хочу местную кухню", "local", "12:57"),
    ("Выхожу в 12:00, прибыть до 13:00, нужно быстрее", "fast", "12:50"),
    ("Выхожу в 12:00, прибыть до 12:55, хочу местную кухню", "local", "12:50"),
    ("Выхожу в 12:00, прибыть до 12:45, хочу местную кухню", "local", None),
]


async def run():
    from backend.routers.ai import application, CACHE
    rows = []
    app = application()
    async with TestClient(TestServer(app)) as client:
        for attempt in (1, 2):
            app[CACHE].clear()
            for text, expected, arrival in CASES:
                start = perf_counter()
                response = await client.post("/parse", json={"text": text})
                q = await response.json()
                assert response.headers.get("X-Decision-Source") == "model", q
                assert q["priority"] == expected
                result = await client.post("/recommend", json=q)
                data = await result.json()
                ms = round(1000 * (perf_counter() - start), 2)
                assert result.status == 200 and data.get("arrival") == arrival
                assert data["status"] == ("ok" if arrival else "empty")
                rows.append(dict(attempt=attempt, text=text, priority=expected,
                                 answer=data, ms=ms))
        async def down(request):
            return web.Response(status=503)
        stub = web.Application()
        stub.router.add_post("/chat", down)
        async with TestServer(stub) as server:
            with patch.dict(os.environ, LLM_URL=str(server.make_url("/chat"))):
                req = {"text": CASES[0][0]}
                r = await client.post("/parse", json=req)
                assert r.headers["X-Decision-Source"] == "cache"
                app[CACHE].clear()
                r = await client.post("/parse", json=req)
                assert r.headers["X-Decision-Source"] == "fallback"
                q = await r.json()
                result = await client.post("/recommend", json=q)
                assert (await result.json())["arrival"] == "12:57"
                r = await client.post("/parse", json={"text":"12:00 до 13:00, не хочу местную кухню"})
                assert r.status == 422 and "вручную" in (await r.json())["message"]
    out = Path("docs/experiments/results/lab5/demo-day.json")
    out.parent.mkdir(exist_ok=True, parents=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf8")
    print("8 model cases, cache, fallback and manual choice OK")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["SMART_DB"] = str(Path(tmp) / "stage.sqlite")
        asyncio.run(run())
