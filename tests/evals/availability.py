"""Low-rate probes of public demo, no load tests against production."""
import json, time, urllib.request, datetime
from pathlib import Path

def sample(n=20, interval=30):
    target="https://smarttour-volga.netlify.app/health"
    rows=[]
    out=Path("docs/experiments/results/lab5/availability.json")
    out.parent.mkdir(exist_ok=True,parents=True)
    for i in range(n):
        start=time.perf_counter()
        stamp=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        try:
            with urllib.request.urlopen(urllib.request.Request(target,headers={"Cache-Control":"no-cache"}),timeout=10) as r:
                ok=r.status==200 and json.load(r).get("ok") is True
                status=r.status
        except Exception as e:
            status=type(e).__name__
            ok=False
        ms=round(1000*(time.perf_counter()-start),1)
        rows.append(dict(utc=stamp,ok=ok,status=status,ms=ms))
        out.write_text(json.dumps(dict(url=target,probes=rows),indent=2),encoding="utf8")
        if i+1<n:
            time.sleep(max(0,interval-ms/1000))
    print(sum(x["ok"] for x in rows),len(rows))
if __name__=="__main__":
    sample()
