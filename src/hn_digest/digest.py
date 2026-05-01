from __future__ import annotations

from dataclasses import dataclass

from openai import AsyncOpenAI

from hn_digest import config
from hn_digest.hn_client import Post

SYSTEM_PROMPT = """\
You are a sharp technology analyst reading Hacker News. Given a post and its top comments, produce a digest with exactly three sections:

1. **Summary** — What the post is about and why it matters (2-4 sentences).
2. **Skeptical View** — Key weaknesses, assumptions, or counterpoints worth considering (2-4 sentences).
3. **Community Discussion** — What the commenters are debating or highlighting (2-4 sentences).

Reply in this JSON format:
{
  "summary": "...",
  "skeptical_view": "...",
  "community_discussion": "..."
}
"""

SYSTEM_PROMPT_TRANSLATED = """\
You are a sharp technology analyst reading Hacker News. Given a post and its top comments, produce a digest with exactly three sections:

1. **Summary** — What the post is about and why it matters (2-4 sentences).
2. **Skeptical View** — Key weaknesses, assumptions, or counterpoints worth considering (2-4 sentences).
3. **Community Discussion** — What the commenters are debating or highlighting (2-4 sentences).

Also translate the post title into the target language.

Reply in this JSON format:
{
  "translated_title": "...",
  "summary": "...",
  "skeptical_view": "...",
  "community_discussion": "..."
}
"""


@dataclass
class Digest:
    summary: str
    skeptical_view: str
    community_discussion: str
    translated_title: str = ""
    cached_at: str = ""


def _build_system_prompt(language: str | None) -> str:
    if language:
        return SYSTEM_PROMPT_TRANSLATED + f"\nRespond in {language}."
    return SYSTEM_PROMPT


def _build_user_content(post: Post) -> str:
    lines = [f"Title: {post.title}", f"URL: {post.url}", f"Score: {post.score}"]
    if post.text:
        lines.append(f"\nPost body:\n{post.text}")
    if post.comments:
        lines.append("\nTop comments:")
        for c in post.comments:
            lines.append(f"- {c.by}: {c.text}")
    return "\n".join(lines)


async def generate_digest(post: Post, language: str | None = None) -> Digest:
    print(f"\nGenerating digest for: {post.title}")
    client = AsyncOpenAI(api_key=config.API_KEY, base_url=config.BASE_URL)
    response = await client.chat.completions.create(
        model=config.MODEL,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": _build_system_prompt(language)},
            {"role": "user", "content": _build_user_content(post)},
        ],
    )
    import json
    data = json.loads(response.choices[0].message.content)
    return Digest(
        summary=data.get("summary", ""),
        skeptical_view=data.get("skeptical_view", ""),
        community_discussion=data.get("community_discussion", ""),
        translated_title=data.get("translated_title", ""),
    )
