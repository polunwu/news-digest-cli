from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _cache_dir() -> Path:
    today = datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")
    path = Path.home() / ".cache" / "hn-digest" / today
    path.mkdir(parents=True, exist_ok=True)
    return path


def get(post_id: int) -> dict[str, Any] | None:
    path = _cache_dir() / f"{post_id}.json"
    if not path.exists():
        return None
    with path.open() as f:
        return json.load(f)


def set(post_id: int, data: dict[str, Any]) -> None:
    path = _cache_dir() / f"{post_id}.json"
    with path.open("w") as f:
        json.dump(data, f, indent=2)
