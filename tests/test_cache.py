import json

import pytest

import hn_digest.cache as cache_module
from hn_digest.cache import get, set


@pytest.fixture(autouse=True)
def tmp_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(cache_module.Path, "home", lambda: tmp_path)


def test_miss_returns_none():
    assert get(9999) is None


def test_write_then_read():
    data = {"post_id": 1, "title": "T", "digest": {"summary": "s", "skeptical_view": "v", "community_discussion": "c"}}
    set(1, data)
    result = get(1)
    assert result == data


def test_overwrite():
    set(2, {"post_id": 2, "title": "old"})
    set(2, {"post_id": 2, "title": "new"})
    assert get(2)["title"] == "new"
