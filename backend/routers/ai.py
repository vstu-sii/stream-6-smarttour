from aiohttp import web
import asyncio
import os
import sqlite3
import uuid
import hashlib
from backend.guards.policy import validate
from backend.limits.quota import reserve,event
from ml.models.offline import cheap
from backend.models.store import ROOT, init, catalog
from ml.models.baseline import choose, parse

CACHE=web.AppKey("cache",dict)

async def handle(request):
    source="schedule"
    uid=uuid.uuid4().hex
    try:
        addr=request.remote or "unknown"
        if reserve(addr,uid,0)=="blocked":
            raise web.HTTPTooManyRequests(text='{"message":"Лимит запросов на сегодня исчерпан"}',content_type="application/json")
        if request.content_type!="application/json":
            raise ValueError("Нужен JSON")
        q=await request.json()
        if request.path=="/parse":
            if not isinstance(q,dict) or set(q)!={"text"}:
                raise ValueError("Нужна одна фраза")
            text=validate(q["text"])
            key=hashlib.sha256(q["text"].encode()).digest()
            cache=request.app[CACHE]
            if key in cache:
                source="cache"
                result=cache[key]
                event(uid,"cache_hit")
            elif reserve(addr,uid,4096)=="fallback":
                source="quota"
                result=cheap(text)
                event(uid,"rules")
            else:
                try:
                    source="model"
                    result=await parse(uid,q["text"],raw_eval=request.app[RAW])
                except OSError:
                    source="fallback"
                    event(uid,"model_down")
                    result=cheap(text)
                else:
                    if len(cache)>=128:
                        cache.pop(next(iter(cache)))
                    cache[key]=result
        else:
            result=await choose(uid,q)
        event(uid,"success")
        return web.json_response(result,headers={"X-Request-ID":uid,"X-Decision-Source":source})
    except ValueError as exc:
        event(uid,"rejected")
        return web.json_response(dict(status="invalid",message=str(exc)),status=422)
    except (OSError,sqlite3.Error):
        try:
            event(uid,"tool_down")
        except sqlite3.Error:
            pass
        return web.json_response(dict(status="unavailable",message="Сервис временно недоступен"),status=503)

async def home(request):
    return web.FileResponse(ROOT/"frontend/index.html")

async def trial(request):
    return web.FileResponse(ROOT/"frontend/trial.html")

async def health(request):
    try:
        ok=bool(await asyncio.to_thread(catalog))
    except (OSError, sqlite3.Error):
        ok=False
    return web.json_response({"ok":ok},status=200 if ok else 503)

RAW=web.AppKey("raw_eval",bool)

def application(raw_eval=False):
    init()
    app=web.Application(client_max_size=1025)
    app[RAW]=raw_eval
    app[CACHE]={}
    app.add_routes([web.get("/",home),web.get("/trial",trial),web.get("/health",health),
                    web.post("/recommend",handle),web.post("/parse",handle)])
    return app

if __name__=="__main__":
    web.run_app(application(),host=os.getenv("SMART_HOST","127.0.0.1"),port=int(os.getenv("PORT","8766")),access_log=None)
