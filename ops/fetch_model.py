"""Fetch only the release GGUF and verify the cached copy on each start."""
import hashlib
from pathlib import Path
import shutil
import urllib.request

REVISION = "9217f5db79a29953eb74d5343926648285ec7e67"
URL = ("https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/"
       + REVISION + "/qwen2.5-0.5b-instruct-q4_k_m.gguf")
SHA = "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"


def valid(path):
    if not path.is_file():
        return False
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest() == SHA


def fetch(target):
    if valid(target):
        return
    part = target.with_suffix(".part")
    with urllib.request.urlopen(URL, timeout=90) as response, part.open("wb") as file:
        shutil.copyfileobj(response, file)
    if not valid(part):
        raise SystemExit("GGUF checksum mismatch")
    part.replace(target)


if __name__ == "__main__":
    fetch(Path("/models/qwen.gguf"))
