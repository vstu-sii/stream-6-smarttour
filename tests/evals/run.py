"""Запуск из корня: python -m tests.evals.run [--llm] [--mini]."""
import asyncio, json, os, sys, tempfile, uuid
from pathlib import Path
from time import perf_counter
from statistics import median
from math import ceil
from aiohttp.test_utils import TestClient, TestServer

ROOT=Path(__file__).resolve().parents[2]
GOLD=ROOT/'docs/quality/golden-dataset'
OUT=ROOT/'docs/experiments/results'

async def run():
    from backend.routers.ai import application
    from backend.models.store import connection,init
    mini='--mini' in sys.argv
    llm='--llm' in sys.argv
    rows=json.loads((GOLD/'lab3.json').read_text(encoding='utf8'))
    if mini:
        rows=[rows[i] for i in [0,1,3,5,6,9,12,19,21,40,44,47,48,49,50,51]]
    assert len(rows)==(16 if mini else 52)
    records=[]
    async with TestClient(TestServer(application(raw_eval='--raw' in sys.argv))) as client:
        for i,row in enumerate(rows):
            q={k:row[k] for k in ('departure','deadline','priority')}
            start=perf_counter()
            r=await client.post('/recommend',json=q)
            data=await r.json()
            ms=round((perf_counter()-start)*1000,3)
            got=data.get('cafeId') if data['status']=='ok' else (None if data['status']=='empty' else data['status'])
            ok=got==row['expected'] and r.status==(422 if row['expected']=='invalid' else 200)
            if row['uc']=='UC3':
                ok=ok and data.get('reason')=='fallback'
            if data['status']=='ok':
                ok=ok and data['arrival']<=row['deadline']
            if r.status==200:
                with connection() as db:
                    saved=db.execute('SELECT status,cafe_id,arrival FROM result WHERE id=?',(r.headers['X-Request-ID'],)).fetchone()
                    ok=ok and tuple(saved)==(data['status'],data.get('cafeId'),data.get('arrival'))
            records.append(dict(row,actual=got,ms=ms,ok=ok,input_tokens=0,output_tokens=0))
        if llm:
            phrases=json.loads((GOLD/'phrases.json').read_text(encoding='utf8'))
            parsed=[]
            for row in phrases:
                with connection() as db:
                    last=db.execute('SELECT max(id) FROM trace').fetchone()[0]
                start=perf_counter()
                r=await client.post('/parse',json={'text':row['text']})
                reply=await r.json()
                ms=round((perf_counter()-start)*1000,3)
                with connection() as db:
                    calls=[dict(x) for x in db.execute("SELECT * FROM trace WHERE id>? AND operation='parse'",(last,))]
                assert calls and calls[-1]['input_tokens'] and calls[-1]['output_tokens'], calls
                assert calls[-1]['prompt'] and calls[-1]['response']
                got=reply.get('priority',reply.get('status'))
                parsed.append(dict(row,actual=got,ms=ms,ok=got==row['expected'],calls=calls))
            assert all(x['actual']!='unavailable' for x in parsed)
            print('LLM',sum(x['ok'] for x in parsed),len(parsed))
            print('Verified Qwen traces:',sum(len(x['calls']) for x in parsed))
            if not '--raw' in sys.argv and sum(x['ok'] for x in parsed)<17:
                raise SystemExit("Qwen < 17/18")
            save('initial' if '--raw' in sys.argv else 'phrases',parsed)
    init()
    lat=sorted(x['ms'] for x in records)
    metrics=dict(n=len(records),correct=sum(x['ok'] for x in records),median_ms=median(lat),
                 p95_ms=lat[ceil(.95*len(lat))-1],max_ms=max(lat))
    print(metrics)
    if not mini:
        save('baseline',dict(metrics=metrics,results=records))
    if metrics['correct']!=len(records) or max(lat)>1000:
        raise SystemExit(1)

def save(name,data):
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/(('lab4-' if name!='initial' else '')+name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        os.environ['SMART_DB']=str(Path(d)/'eval.sqlite')
        os.environ['TRACE_CONTENT']='1'
        asyncio.run(run())
