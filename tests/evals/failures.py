"""Check model outage with a local 503 stub, then isolate and restore SQLite."""
import asyncio
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer


async def run():
    from backend.routers.ai import application
    from backend.models import store
    calls = 0
    results = []

    async def down(request):
        nonlocal calls
        calls += 1
        return web.Response(status=503)

    provider = web.Application()
    provider.router.add_post("/chat", down)
    q = dict(departure="12:00", deadline="13:00", priority="local")
    async with TestServer(provider) as stub, TestClient(TestServer(application())) as client:
        with patch.dict(os.environ, LLM_URL=str(stub.make_url("/chat")), TOKEN_LIMIT="100000"):
            for phrase, want in [("тороплюсь", "fast"), ("волгоградскую кухню", "local"),
                                 ("быстрее", "fast"), ("не хочу местную кухню", "invalid")]:
                start = calls
                r = await client.post("/parse", json={"text": "12:00 до 13:00, " + phrase})
                data = await r.json()
                got = data.get("priority", data.get("status"))
                results.append(dict(outage="model", phrase=phrase, calls=calls-start, http=r.status, actual=got))
                assert calls-start == 2 and got == want and r.status == (422 if want == "invalid" else 200)
        for outage in (True, False):
            with patch.object(store, "PATH", store.PATH.parent if outage else store.PATH):
                for path, body in [("/health", None), ("/recommend", q)]:
                    r = await client.post(path, json=body) if body else await client.get(path)
                    data = await r.json()
                    results.append(dict(outage="db" if outage else "recovered", path=path, http=r.status, body=data))
                    assert r.status == (503 if outage else 200)
                    if not body:
                        assert data["ok"] == (not outage)
                    elif not outage:
                        assert data["arrival"] == "12:57"
    out = Path("docs/experiments/results/lab5")
    out.mkdir(exist_ok=True, parents=True)
    (out/"failures.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf8")
    print("Failure and recovery checks passed", len(results))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["SMART_DB"] = str(Path(tmp) / "check.sqlite")
        asyncio.run(run())
