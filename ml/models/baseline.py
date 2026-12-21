import json
import os
import re
import asyncio
import aiohttp
from smart_tour import recommend, minutes, clock
from ml.tracing.sdk import span
from backend.models.store import catalog, save

def choose(uid,q):
    if not isinstance(q,dict) or set(q)!={"departure","deadline","priority"}:
        raise ValueError("Заполни три поля")
    with span(uid,"recommend","schedule-v2",json.dumps(q,ensure_ascii=False)) as log:
        log.update(input_tokens=0,output_tokens=0,status="invalid")
        cafes=catalog()
        if not cafes:
            raise OSError("catalog")
        c=recommend(**q,cafes=cafes)
        if c is None:
            result=dict(status="empty",reason="no_feasible_stop")
        else:
            reason="fastest" if q["priority"]=="fast" else ("local" if c.local else "fallback")
            result=dict(status="ok",cafeId=c.id,name=c.name,arrival=clock(c.arrival),
                        start=clock(c.lunch_start),end=clock(c.lunch_end),
                        spare=minutes(q["deadline"])-c.arrival,reason=reason)
        save(uid,result)
        log.update(status=result["status"],response=json.dumps(result,ensure_ascii=False))
        return result

PROMPT="""Определи приоритет туриста. Ответ только JSON. Если важнее местная кухня, priority=local. Если важнее скорость, priority=fast. Если не сказано или неясно, priority=unknown."""
SCHEMA={"type":"object","properties":{"priority":{"type":"string","enum":["fast","local","unknown"]}},
        "required":["priority"],"additionalProperties":False}

async def parse(uid,text,raw_eval=False):
    if not isinstance(text,str) or len(text)>200:
        raise ValueError("Нужна фраза до 200 символов.")
    times=re.findall(r"(?<![0-9])[0-9]{2}:[0-9]{2}(?![0-9])",text)
    if len(times)!=2 or minutes(times[0])>=minutes(times[1]):
        raise ValueError("Сначала укажи выход, затем срок в формате ЧЧ:ММ.")
    url=os.getenv("LLM_URL")
    if not url:
        raise OSError("offline")
    model=os.getenv("LLM_MODEL","qwen2.5-0.5b")
    messages=[dict(role="system",content=PROMPT),dict(role="user",content=text)]
    payload=dict(model=model,messages=messages,temperature=0,seed=42,max_tokens=32,
                 response_format=dict(type="json_schema",json_schema=dict(name="choice",schema=SCHEMA)))
    for attempt in range(2):
        try:
            with span(uid,"parse",model,json.dumps(messages,ensure_ascii=False)) as log:
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12)) as client:
                    async with client.post(url,json=payload,allow_redirects=False) as r:
                        r.raise_for_status()
                        data=await r.json()
                try:
                    raw=data["choices"][0]["message"]["content"]
                    log.update(response=raw,input_tokens=data["usage"]["prompt_tokens"],
                               output_tokens=data["usage"]["completion_tokens"])
                    priority=json.loads(raw)["priority"]
                except (KeyError,TypeError,IndexError,ValueError) as exc:
                    raise OSError("bad response") from exc
                # Явное отрицание и равные приоритеты требуют решения человека.
                unclear = re.search(r"\b(не хочу(?! спешить\b)|не нужна|без предпочтений|одинаково|поровну)\b",text.casefold())
                if not raw_eval and re.search(r"\bно (?:сегодня |сейчас )?(?:тороплюсь|спешу)\b",text.casefold()):
                    priority="fast"
                if (unclear and not raw_eval) or priority not in ("fast","local"):
                    log["status"]="uncertain"
                    raise ValueError("Выбери приоритет вручную.")
                log["status"]="ok"
                return dict(departure=times[0],deadline=times[1],priority=priority)
        except (aiohttp.ClientError,TimeoutError,OSError) as exc:
            if attempt:
                raise OSError("LLM unavailable") from exc
            await asyncio.sleep(.2)
