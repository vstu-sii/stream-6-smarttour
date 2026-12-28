"""Paired replay, same engine, rules and seed. Separate cache pass."""
import os, asyncio, tempfile, json, uuid, time
from pathlib import Path

async def run():
    from backend.models.store import init, connection
    from ml.models import baseline
    init()
    cases=json.loads(Path("docs/quality/golden-dataset/phrases.json").read_text(encoding="utf8"))
    Path("docs/experiments/results").mkdir(parents=True,exist_ok=True)
    report={}
    for variant in "AB":
        baseline.PROMPT=Path(f"ml/prompts_v2/{variant}.txt").read_text(encoding="utf8").strip()
        rows=[]
        for i,row in enumerate(cases):
            uid=uuid.uuid4().hex
            start=time.perf_counter()
            try:
                got=(await baseline.parse(uid,row["text"]))["priority"]
            except ValueError:
                got="invalid"
            with connection() as db:
                tokens=db.execute("select sum(input_tokens+output_tokens) from trace where request_id=?",(uid,)).fetchone()[0]
            assert tokens
            rows.append(dict(index=i,expected=row["expected"],actual=got,correct=got==row["expected"],tokens=tokens,ms=round(1000*(time.perf_counter()-start),2)))
        report[variant]=dict(rows=rows,correct=sum(r["correct"] for r in rows),tokens=sum(r["tokens"] for r in rows))
        print(variant,report[variant]["correct"],report[variant]["tokens"])
    Path("docs/experiments/results/ab.json").write_text(json.dumps(report,indent=2),encoding="utf8")

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        os.environ["SMART_DB"]=d+"/ab.sqlite"
        asyncio.run(run())
