"""Independent switches, same inputs, no application cache."""
import asyncio
import json
import os
import tempfile
from pathlib import Path

OUT = Path("docs/experiments/results/lab5")


async def evaluate():
    from backend.models.store import init
    from ml.models.baseline import parse

    init()
    cases = json.loads(Path("docs/quality/golden-dataset/phrases.json").read_text(encoding="utf8"))
    results = {}
    for mode, flags in [("full", {}), ("no_ambiguity", {"ambiguity": False}),
                        ("no_urgency", {"urgency": False}), ("raw", {"raw_eval": True})]:
        rows = []
        for i, case in enumerate(cases, 1):
            try:
                actual = (await parse(f"{mode}-{i}", case["text"], **flags))["priority"]
            except ValueError:
                actual = "invalid"
            rows.append(dict(id=i, actual=actual, ok=actual == case["expected"]))
        results[mode] = rows
        print(mode, sum(r["ok"] for r in rows), [r["id"] for r in rows if not r["ok"]])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ablation.json").write_text(json.dumps(results, indent=2))
    assert len(cases) == 18 and sum(r["ok"] for r in results["full"]) >= 17


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["SMART_DB"] = str(Path(tmp) / "ablation.sqlite")
        asyncio.run(evaluate())
