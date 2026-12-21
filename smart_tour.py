from dataclasses import dataclass
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
LUNCH_MINUTES = 30


def minutes(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{2}:[0-9]{2}", value):
        raise ValueError("Укажи время в формате ЧЧ:ММ.")
    hours, minute = map(int, value.split(":"))
    if hours > 23 or minute > 59:
        raise ValueError("Укажи время от 00:00 до 23:59.")
    return hours * 60 + minute


def clock(value):
    return f"{value // 60:02d}:{value % 60:02d}"


@dataclass(frozen=True)
class Stop:
    id: str
    name: str
    local: bool
    lunch_start: int
    lunch_end: int
    arrival: int


def recommend(departure, deadline, priority, cafes=None):
    start, limit = minutes(departure), minutes(deadline)
    if start >= limit:
        raise ValueError("Срок прибытия должен быть позже отправления в тот же день.")
    if priority not in ("fast", "local"):
        raise ValueError("Выбери один из двух приоритетов.")
    if cafes is None:
        cafes = json.loads((ROOT / "data/cafes.json").read_text(encoding="utf-8"))
    options = []
    for cafe in cafes:
        lunch_start = start + cafe["to"]
        lunch_end = lunch_start + LUNCH_MINUTES
        arrival = lunch_end + cafe["from"]
        if minutes(cafe["opens"]) <= lunch_start and lunch_end <= minutes(cafe["closes"]) and arrival <= limit:
            options.append(Stop(cafe["id"], cafe["name"], cafe["local"], lunch_start, lunch_end, arrival))
    return min(options, key=lambda stop: (priority == "local" and not stop.local, stop.arrival, stop.id), default=None)
