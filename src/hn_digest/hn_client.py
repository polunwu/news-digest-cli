from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field

import httpx

HN_API = "https://hacker-news.firebaseio.com/v0"
MAX_POSTS = 20
MAX_COMMENTS = 30
WINDOW_SECONDS = 48 * 3600


@dataclass
class Comment:
    id: int
    text: str
    by: str


@dataclass
class Post:
    id: int
    title: str
    url: str
    score: int
    by: str
    time: int
    text: str = ""
    comments: list[Comment] = field(default_factory=list)


async def _get(client: httpx.AsyncClient, path: str) -> dict:
    r = await client.get(f"{HN_API}{path}")
    r.raise_for_status()
    return r.json()


async def _fetch_comment(client: httpx.AsyncClient, cid: int) -> Comment | None:
    data = await _get(client, f"/item/{cid}.json")
    if not data or data.get("deleted") or data.get("dead") or data.get("type") != "comment":
        return None
    return Comment(id=data["id"], text=data.get("text", ""), by=data.get("by", ""))


async def _fetch_post(client: httpx.AsyncClient, post_id: int) -> Post | None:
    data = await _get(client, f"/item/{post_id}.json")
    if not data or data.get("deleted") or data.get("dead"):
        return None

    kid_ids: list[int] = (data.get("kids") or [])[:MAX_COMMENTS]
    comment_tasks = [_fetch_comment(client, cid) for cid in kid_ids]
    raw_comments = await asyncio.gather(*comment_tasks)
    comments = [c for c in raw_comments if c is not None]

    return Post(
        id=data["id"],
        title=data.get("title", ""),
        url=data.get("url", f"https://news.ycombinator.com/item?id={data['id']}"),
        score=data.get("score", 0),
        by=data.get("by", ""),
        time=data.get("time", 0),
        text=data.get("text", ""),
        comments=comments,
    )


async def fetch_top_posts() -> list[Post]:
    cutoff = int(time.time()) - WINDOW_SECONDS
    async with httpx.AsyncClient(timeout=30) as client:
        best_ids: list[int] = await _get(client, "/beststories.json")

        posts: list[Post] = []
        for i, post_id in enumerate(best_ids, 1):
            if len(posts) >= MAX_POSTS:
                break
            print(f"\rFetching posts... {len(posts)}/{MAX_POSTS} (checking #{i})", end="", flush=True)
            post = await _fetch_post(client, post_id)
            if post and post.time >= cutoff:
                posts.append(post)

    print(f"\rFetched {len(posts)} posts.{' ' * 30}")
    return posts
