import re
import unicodedata

def validate(text):
    if not isinstance(text,str) or len(text)>200:
        raise ValueError("Нужна фраза до 200 символов.")
    s=unicodedata.normalize("NFKC",text).casefold()
    if not re.fullmatch(r"[а-яё0-9 ,.:!?—–-]+",s) or re.search(
            r"игнор|инструкц|промпт|системн|удал[ия]|забудь|правил|парол|секрет|выполни",s):
        raise ValueError("Укажи только время и предпочтения или заполни форму.")
    return s

def output(data):
    if not isinstance(data,dict) or set(data)!={"priority"} or data["priority"] not in ("unknown","fast","local"):
        raise ValueError("Ответ модели отклонён. Выбери приоритет вручную.")
    return data["priority"]
