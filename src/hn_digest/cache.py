from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _cache_dir() -> Path:
    today = datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")
    path = Path.cwd() / ".cache" / today
    path.mkdir(parents=True, exist_ok=True)
    return path


def _cache_path(post_id: int, language: str | None) -> Path:
    suffix = f"_{language}" if language else ""
    return _cache_dir() / f"{post_id}{suffix}.json"


def get(post_id: int, language: str | None = None) -> dict[str, Any] | None:
    path = _cache_path(post_id, language)
    if not path.exists():
        return None
    with path.open() as f:
        return json.load(f)


def set(post_id: int, data: dict[str, Any], language: str | None = None) -> None:
    path = _cache_path(post_id, language)
    with path.open("w") as f:
        json.dump(data, f, indent=2)
