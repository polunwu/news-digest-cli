from __future__ import annotations

from enum import Enum
from typing import Callable

from hn_digest.digest import Digest
from hn_digest.hn_client import Post


class Status(str, Enum):
    LOADING = "loading"
    DONE = "done"
    CACHED = "cached"


class PostEntry:
    def __init__(self, post: Post, status: Status = Status.LOADING) -> None:
        self.post = post
        self.status = status
        self.digest: Digest | None = None


class PostStore:
    def __init__(self, posts: list[Post]) -> None:
        self._entries: list[PostEntry] = [PostEntry(p) for p in posts]
        self._listeners: list[Callable[[int], None]] = []

    def subscribe(self, fn: Callable[[int], None]) -> None:
        self._listeners.append(fn)

    def _notify(self, index: int) -> None:
        for fn in self._listeners:
            fn(index)

    @property
    def entries(self) -> list[PostEntry]:
        return self._entries

    def mark_cached(self, post_id: int, digest: Digest) -> None:
        for i, entry in enumerate(self._entries):
            if entry.post.id == post_id:
                entry.status = Status.CACHED
                entry.digest = digest
                self._notify(i)
                return

    def update_digest(self, post_id: int, digest: Digest) -> None:
        for i, entry in enumerate(self._entries):
            if entry.post.id == post_id:
                entry.status = Status.DONE
                entry.digest = digest
                self._notify(i)
                return
