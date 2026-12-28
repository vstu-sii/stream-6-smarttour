"""Разбор простых запросов при недоступности Qwen."""
import re
from smart_tour import minutes


def cheap(text):
    times = re.findall(r"(?<![0-9])[0-9]{2}:[0-9]{2}(?![0-9])", text)
    fast = bool(re.search(r"быстр|спеш|скорост|\bтороплюсь\b", text))
    local = bool(re.search(r"местн|региона|\bволгоградск", text))
    if (len(times) != 2 or minutes(times[0]) >= minutes(times[1])
            or fast == local or re.search(r"\b(?:не|без)\b", text)):
        raise ValueError("Выбери приоритет вручную.")
    return dict(departure=times[0], deadline=times[1], priority="fast" if fast else "local")
