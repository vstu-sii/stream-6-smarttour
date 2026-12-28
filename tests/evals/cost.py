import asyncio, json, os, tempfile
from pathlib import Path
from aiohttp.test_utils import TestClient, TestServer

async def run():
    from backend.routers.ai import application,CACHE
    from backend.models.store import connection
    rows={}
    async with TestClient(TestServer(application())) as client:
        for enabled in (False,True):
            client.app[CACHE].clear()
            with connection() as db:
                last=db.execute("select coalesce(max(id),0) from trace").fetchone()[0]
            for i in range(3):
                if not enabled:
                    client.app[CACHE].clear()
                r=await client.post("/parse",json={"text":"12:00 до 13:00, хочу местную кухню"})
                assert (await r.json())["priority"]=="local"
            with connection() as db:
                n,t=db.execute("select count(*),sum(input_tokens+output_tokens) from trace where id>?",(last,)).fetchone()
            assert n==(1 if enabled else 3) and t
            rows["cached" if enabled else "cold"]=dict(calls=n,tokens=t)
    print(rows)
    Path("docs/experiments/results/lab5").mkdir(parents=True,exist_ok=True)
    Path("docs/experiments/results/lab5/cost.json").write_text(json.dumps(rows,indent=2))

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        os.environ["SMART_DB"]=d+"/cost.sqlite"
        asyncio.run(run())
