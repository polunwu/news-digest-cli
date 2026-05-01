from __future__ import annotations

import argparse
import asyncio

from hn_digest import cache, config
from hn_digest.app import HNDigestApp
from hn_digest.digest import Digest, generate_digest
from hn_digest.hn_client import fetch_top_posts
from hn_digest.store import PostStore, Status


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="HN News Digest — top 10 posts from the last 48 hours")
    parser.add_argument("--language", metavar="CODE", help="Translate output (e.g. zh-tw, ja, es)")
    return parser.parse_args()


async def _run_workers(store: PostStore, language: str | None) -> None:
    tasks = []
    for entry in store.entries:
        if entry.status != Status.CACHED:
            tasks.append(_digest_one(store, entry.post, language))
    await asyncio.gather(*tasks)


async def _digest_one(store: PostStore, post, language: str | None) -> None:
    digest = await generate_digest(post, language)
    # print(f"\n--- Digest for: {post.title} ---")
    # print(f"  Summary: {digest.summary}")
    # print(f"  Skeptical View: {digest.skeptical_view}")
    # print(f"  Community Discussion: {digest.community_discussion}")
    store.update_digest(post.id, digest)
    cache.set(post.id, {
        "post_id": post.id,
        "title": post.title,
        "url": post.url,
        "score": post.score,
        "fetched_at": str(post.time),
        "digest": {
            "summary": digest.summary,
            "skeptical_view": digest.skeptical_view,
            "community_discussion": digest.community_discussion,
            "translated_title": digest.translated_title,
        },
    }, language)


async def _bootstrap(store: PostStore, language: str | None) -> None:
    app_task = asyncio.create_task(asyncio.sleep(0))  # yield to let app mount
    await _run_workers(store, language)
    _ = app_task


def main() -> None:
    args = _parse_args()

    # Validate config eagerly so we fail before launching the TUI
    _ = config.API_KEY, config.BASE_URL

    posts = asyncio.run(fetch_top_posts())
    print(f"\n=== Fetched {len(posts)} posts ===")
    for p in posts:
        print(f"  [{p.score}] {p.title} ({len(p.comments)} comments) — {p.url}")
    store = PostStore(posts)

    # Pre-populate from cache
    for entry in store.entries:
        cached = cache.get(entry.post.id, args.language)
        if cached and "digest" in cached:
            d = cached["digest"]
            store.mark_cached(entry.post.id, Digest(
                summary=d.get("summary", ""),
                skeptical_view=d.get("skeptical_view", ""),
                community_discussion=d.get("community_discussion", ""),
                translated_title=d.get("translated_title", ""),
            ))

    app = HNDigestApp(store)

    async def run_with_workers() -> None:
        worker = asyncio.create_task(_run_workers(store, args.language))
        await app.run_async()
        worker.cancel()

    asyncio.run(run_with_workers())


if __name__ == "__main__":
    main()
