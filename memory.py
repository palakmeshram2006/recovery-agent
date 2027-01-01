"""Long-term memory: remembers which warehouse failed for which city."""
import json
from pathlib import Path


def load(path):
    file = Path(path)
    if not file.exists():
        return {}
    return json.loads(file.read_text(encoding="utf-8"))


def remember(path, city, warehouse, reason):
    data = load(path)
    data.setdefault(city, {})[warehouse] = reason
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")
