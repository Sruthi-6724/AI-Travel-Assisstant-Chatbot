import json
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data.json"


@lru_cache(maxsize=1)
def load_data():
    """Read data.json once and reuse it."""
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)