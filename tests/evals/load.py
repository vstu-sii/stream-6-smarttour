"""Bounded local bursts against an isolated child process and a fresh DB."""
import asyncio
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import aiohttp

CASES = [("13:00", "fast", "lunch"), ("13:00", "local", "local"),
         ("12:55", "local", "lunch"), ("12:45", "local", None)]


async def profile(url):
    rows = []
    timeout = aiohttp.ClientTimeout(total=12)
    async with aiohttp.ClientSession(timeout=timeout, connector=aiohttp.TCPConnector(limit=256)) as http:
        async def hit(i):
            deadline, priority, expected = CASES[i % len(CASES)]
            start = time.perf_counter()
            try:
                async with http.post(url, json=dict(departure="12:00", deadline=deadline, priority=priority)) as r:
                    data = await r.json()
                    ok = r.status == 200 and data.get("cafeId") == expected and data.get("status") == ("ok" if expected else "empty")
                    status = r.status
            except (aiohttp.ClientError, TimeoutError, ValueError) as error:
                status, ok = type(error).__name__, False
            return dict(uc=i % 4 + 1, ms=round((time.perf_counter()-start)*1000, 2), ok=ok, status=status)

        for i in range(4):
            assert (await hit(i))["ok"]
        for n in [1, 4, 16, 32, 64, 96, 128, 192, 256]:
            samples = []
            start = time.perf_counter()
            for batch in range(max(3, 32 // n)):
                samples.extend(await asyncio.gather(*(hit(i+batch*n) for i in range(n))))
            elapsed = time.perf_counter()-start
            latency = sorted(r["ms"] for r in samples)
            p95 = latency[math.ceil(.95*len(latency))-1]
            errors = sum(not r["ok"] for r in samples)
            row = dict(concurrency=n, requests=len(samples), rps=round(len(samples)/elapsed, 2),
                       p95=p95, maximum=max(latency), errors=errors, passed=p95 <= 1000 and not errors)
            print(row, flush=True)
            rows.append(dict(row, samples=samples))
            if not row["passed"]:
                break
    out = Path("docs/experiments/results/lab5")
    out.mkdir(exist_ok=True, parents=True)
    (out/"load.json").write_text(json.dumps(rows, separators=(",", ":")))


def serve():
    from backend.routers.ai import application
    from aiohttp import web
    from aiohttp.test_utils import TestServer

    async def child():
        async with TestServer(application(), host="127.0.0.1") as server:
            print(server.make_url("/recommend"), flush=True)
            await asyncio.Event().wait()
    asyncio.run(child())


if __name__ == "__main__":
    if "--child" in sys.argv:
        serve()
    else:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile() as logs:
            env = dict(os.environ, SMART_DB=str(Path(tmp)/"load.sqlite"), REQUEST_LIMIT="10000")
            with subprocess.Popen([sys.executable, "-m", "tests.evals.load", "--child"],
                                  stdout=subprocess.PIPE, stderr=logs, env=env) as app:
                try:
                    url = app.stdout.readline().decode().strip()
                    assert url.startswith("http://127.0.0.1:")
                    import threading
                    threading.Thread(target=app.stdout.read, daemon=True).start()
                    asyncio.run(profile(url))
                finally:
                    app.terminate()
                    app.wait()
