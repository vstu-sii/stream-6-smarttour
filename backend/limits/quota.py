import os, hashlib, json
from datetime import datetime, timezone
from backend.models.store import connection

def event(uid,kind,amount=0):
    print(json.dumps(dict(request_id=uid,event=kind,value=amount)),flush=True)
    with connection() as db:
        db.execute("INSERT INTO event(uid,kind,amount) VALUES(?,?,?)",(uid,kind,amount))

def reserve(address,uid,amount):
    day=datetime.now(timezone.utc).date().isoformat()
    key=hashlib.sha256((day+address).encode()).hexdigest()
    maximum=int(os.getenv("TOKEN_LIMIT","100000"))
    with connection() as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM quota WHERE day<>?",(day,))
        db.execute("INSERT OR IGNORE INTO quota VALUES(?,?,0,0)",(day,key))
        n,t=db.execute("SELECT requests,tokens FROM quota WHERE client=?",(key,)).fetchone()
        if not amount and n>=int(os.getenv("REQUEST_LIMIT","100")):
            mode="blocked"
        elif t+amount>maximum:
            mode="fallback"
        else:
            mode="ok"
        db.execute("UPDATE quota SET requests=requests+?,tokens=tokens+? WHERE client=?",(int(not amount),amount if mode=="ok" else 0,key))
    if mode=="blocked":
        event(uid,"request_limit")
    elif amount and (mode=="fallback" or t<.8*maximum<=t+amount):
        event(uid,"token_alert",t+amount)
    return mode
