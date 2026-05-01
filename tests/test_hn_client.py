import time

import pytest
import respx
from httpx import Response

from hn_digest.hn_client import HN_API, MAX_COMMENTS, WINDOW_SECONDS, fetch_top_posts


def _post_item(post_id: int, age_seconds: int = 3600, kids: list[int] | None = None) -> dict:
    return {
        "id": post_id,
        "type": "story",
        "title": f"Post {post_id}",
        "url": f"https://example.com/{post_id}",
        "score": 100,
        "by": "user",
        "time": int(time.time()) - age_seconds,
        "kids": kids or [],
    }


def _comment_item(cid: int) -> dict:
    return {"id": cid, "type": "comment", "text": f"comment {cid}", "by": "commenter"}


@pytest.mark.asyncio
async def test_filters_old_posts():
    recent_id, old_id = 1, 2
    recent = _post_item(recent_id, age_seconds=3600)
    old = _post_item(old_id, age_seconds=WINDOW_SECONDS + 7200)

    with respx.mock:
        respx.get(f"{HN_API}/beststories.json").mock(return_value=Response(200, json=[recent_id, old_id]))
        respx.get(f"{HN_API}/item/{recent_id}.json").mock(return_value=Response(200, json=recent))
        respx.get(f"{HN_API}/item/{old_id}.json").mock(return_value=Response(200, json=old))

        posts = await fetch_top_posts()

    assert len(posts) == 1
    assert posts[0].id == recent_id


@pytest.mark.asyncio
async def test_caps_comments_at_max():
    kid_ids = list(range(100, 100 + MAX_COMMENTS + 5))
    post = _post_item(42, kids=kid_ids)

    with respx.mock:
        respx.get(f"{HN_API}/beststories.json").mock(return_value=Response(200, json=[42]))
        respx.get(f"{HN_API}/item/42.json").mock(return_value=Response(200, json=post))
        for cid in kid_ids[:MAX_COMMENTS]:
            respx.get(f"{HN_API}/item/{cid}.json").mock(return_value=Response(200, json=_comment_item(cid)))

        posts = await fetch_top_posts()

    assert len(posts[0].comments) == MAX_COMMENTS
