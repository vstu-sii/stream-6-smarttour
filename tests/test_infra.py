import os, unittest, tempfile, asyncio
from unittest.mock import patch
from pathlib import Path
from aiohttp.test_utils import TestClient,TestServer
from backend.models import store
from backend.routers.ai import application
from backend.guards.policy import output
from ml.tools.schedule import lookup

class Infra(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        db=patch.object(store,"PATH",Path(d.name)/"test.sqlite")
        db.start()
        self.addCleanup(db.stop)
        self.client=TestClient(TestServer(application()))
        await self.client.start_server()
        self.addAsyncCleanup(self.client.close)
        self.phrase={"text":"12:00 до 13:00, хочу местную кухню"}
        self.query=dict(departure="12:00",deadline="13:00",priority="local")

    async def test_confirmation(self):
        with patch("backend.routers.ai.parse",return_value=self.query) as model:
            for i in range(2):
                response=await self.client.post("/parse",json=self.phrase)
                self.assertEqual(await response.json(),self.query)
            self.assertEqual(model.await_count,1)
        with store.connection() as db:
            self.assertEqual(db.execute("select count(*) from result").fetchone()[0],0)
        r=await self.client.post("/recommend",json=self.query)
        self.assertEqual((await r.json())["arrival"],"12:57")
        with store.connection() as db:
            self.assertEqual(db.execute("select cafe_id from result").fetchone()[0],"local")

    async def test_limits(self):
        with patch.dict(os.environ,TOKEN_LIMIT="1",REQUEST_LIMIT="1"):
            r=await self.client.post("/parse",json=self.phrase)
            self.assertEqual(await r.json(),self.query)
            self.assertEqual((await self.client.post("/parse",json=self.phrase)).status,429)
        with store.connection() as db:
            events={x[0] for x in db.execute("select kind from event")}
            self.assertTrue({"token_alert","rules","request_limit"}<=events)

    async def test_refusal(self):
        with self.assertRaises(PermissionError):
            await lookup(self.query,permission="write")
        with self.assertRaises(asyncio.TimeoutError):
            await lookup(self.query,permission="schedule.read",timeout=0)
        with patch("ml.models.baseline.lookup",side_effect=TimeoutError()):
            self.assertEqual((await self.client.post("/recommend",json=self.query)).status,503)
        with self.assertRaises(ValueError):
            output({"priority":"local","sql":"write"})
        with patch("backend.routers.ai.parse",side_effect=OSError()):
            self.assertEqual(await (await self.client.post("/parse",json=self.phrase)).json(),self.query)

    async def test_boundary(self):
        for path,body,status in [("/recommend",dict(self.query,admin=True),422),("/parse",{"text":"а"+" "*200},422),("/parse",{"text":"я"*2000},413),("/private",{},404)]:
            self.assertEqual((await self.client.post(path,json=body)).status,status)

    async def test_daily_warning(self):
        with patch.dict(os.environ,TOKEN_LIMIT="5000"), patch("backend.routers.ai.parse",return_value=self.query):
            self.assertEqual((await self.client.post("/parse",json=self.phrase)).status,200)
        with store.connection() as db:
            self.assertEqual(db.execute("select amount from event where kind='token_alert'").fetchone()[0],4096)
