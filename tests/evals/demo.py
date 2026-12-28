"""One pass of normal public demo requests, no fault injection."""
import datetime
import json
import urllib.error
import urllib.request
from pathlib import Path
import time

HOST = "https://smarttour-volga.netlify.app"


def check():
    rows = []
    for case, deadline, priority in [(1,"13:00","fast"), (2,"13:00","local"),
                                    (3,"12:55","local"), (4,"12:40","local"),
                                    (5,"11:45","fast"), (6,None,None)]:
        path = "/recommend" if deadline else "/parse"
        body = (dict(departure="12:00", deadline=deadline, priority=priority, duration="30", budget="0")
                if deadline else {"text": "12:00 до 13:00, хочу местную кухню"})
        req = urllib.request.Request(HOST+path, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        try:
            try:
                response = urllib.request.urlopen(req,timeout=12)
            except urllib.error.HTTPError as error:
                response = error
            with response:
                status = response.code
                result = json.load(response)
        except (OSError,ValueError) as error:
            status, result = type(error).__name__, None
        rows.append(dict(uc=case, utc=stamp, request=body, status=status, result=result))
        print(case, status, result)
        time.sleep(1)
    out = Path("docs/experiments/results/lab5")
    out.mkdir(exist_ok=True, parents=True)
    (out/"demo.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf8")


if __name__ == "__main__":
    check()
