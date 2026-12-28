"""Read-only tool. No SQL, path or URL accepted from the caller."""
import asyncio
from backend.models.store import catalog
from smart_tour import recommend

async def lookup(args, *, permission, timeout=1):
    if permission!="schedule.read":
        raise PermissionError("schedule.read")
    if not isinstance(args,dict) or set(args)!={"departure","deadline","priority"}:
        raise ValueError("Заполни три поля")
    def read():
        cafes=catalog()
        if not cafes:
            raise OSError("catalog")
        return recommend(**args,cafes=cafes)
    return await asyncio.wait_for(asyncio.to_thread(read),timeout)
