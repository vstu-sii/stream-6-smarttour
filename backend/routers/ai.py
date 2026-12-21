import asyncio
import os
import sqlite3
import uuid
from aiohttp import web
from backend.models.store import ROOT, init, catalog
from ml.models.baseline import choose, parse

async def handle(request):
    uid=uuid.uuid4().hex
    try:
        if request.content_type!="application/json":
            raise ValueError("Нужен JSON")
        q=await request.json()
        if request.path=="/parse":
            if not isinstance(q,dict) or set(q)!={"text"}:
                raise ValueError("Нужна одна фраза")
            result=await parse(uid,q["text"],raw_eval=request.app[RAW])
        else:
            result=await asyncio.to_thread(choose,uid,q)
        return web.json_response(result,headers={"X-Request-ID":uid})
    except ValueError as exc:
        return web.json_response(dict(status="invalid",message=str(exc)),status=422)
    except (OSError,sqlite3.Error):
        return web.json_response(dict(status="unavailable",message="Сервис временно недоступен"),status=503)

async def home(request):
    return web.FileResponse(ROOT/"frontend/index.html")

async def health(request):
    ok=bool(await asyncio.to_thread(catalog))
    return web.json_response({"ok":ok},status=200 if ok else 503)

RAW=web.AppKey("raw_eval",bool)

def application(raw_eval=False):
    init()
    app=web.Application(client_max_size=1025)
    app[RAW]=raw_eval
    app.add_routes([web.get("/",home),web.get("/health",health),
                    web.post("/recommend",handle),web.post("/parse",handle)])
    return app

if __name__=="__main__":
    web.run_app(application(),host=os.getenv("SMART_HOST","127.0.0.1"),port=int(os.getenv("PORT","8766")),access_log=None)
