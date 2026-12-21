import os
from contextlib import contextmanager
from opentelemetry.sdk.trace import TracerProvider
from backend.models.store import connection

tracer = TracerProvider().get_tracer("smarttour")

@contextmanager
def span(uid, operation, model, prompt):
    with tracer.start_as_current_span(operation) as s:
        info = dict(status="error", input_tokens=None, output_tokens=None, response="")
        try:
            yield info
        finally:
            import time
            ms = round((time.time_ns()-s.start_time)/1e6,3)
            capture = os.getenv("TRACE_CONTENT")=="1"
            for k,v in dict(info,request_id=uid,model=model).items():
                if v is not None and k!="response":
                    s.set_attribute(k,v)
            with connection() as db:
                db.execute("""INSERT INTO trace(request_id,operation,model,duration_ms,
                    input_tokens,output_tokens,prompt,response,status) VALUES(?,?,?,?,?,?,?,?,?)""",
                    (uid, operation, model, ms, info["input_tokens"], info["output_tokens"],
                     prompt if capture else "[скрыто]",info["response"] if capture else "[скрыто]",info["status"]))
