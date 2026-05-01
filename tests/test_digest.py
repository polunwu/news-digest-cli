import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from hn_digest.digest import Digest, _build_system_prompt, _build_user_content, generate_digest
from hn_digest.hn_client import Comment, Post


def _make_post(comments: list[Comment] | None = None) -> Post:
    return Post(
        id=1, title="Test Post", url="https://example.com", score=200,
        by="author", time=0, text="Body text", comments=comments or [],
    )


def test_translation_injector_appends_language():
    prompt = _build_system_prompt("zh-tw")
    assert "zh-tw" in prompt


def test_translation_injector_noop_when_none():
    prompt = _build_system_prompt(None)
    assert "Respond in" not in prompt


def test_user_content_includes_comments():
    post = _make_post(comments=[Comment(id=10, text="great post", by="alice")])
    content = _build_user_content(post)
    assert "alice" in content
    assert "great post" in content


@pytest.mark.asyncio
async def test_generate_digest_parses_response():
    fake_response_json = json.dumps({
        "summary": "A summary.",
        "skeptical_view": "A skeptical view.",
        "community_discussion": "The community says X.",
    })

    mock_choice = MagicMock()
    mock_choice.message.content = fake_response_json
    mock_completion = MagicMock()
    mock_completion.choices = [mock_choice]

    with patch("hn_digest.digest.AsyncOpenAI") as MockClient:
        instance = MockClient.return_value
        instance.chat = MagicMock()
        instance.chat.completions = MagicMock()
        instance.chat.completions.create = AsyncMock(return_value=mock_completion)

        digest = await generate_digest(_make_post())

    assert digest.summary == "A summary."
    assert digest.skeptical_view == "A skeptical view."
    assert digest.community_discussion == "The community says X."
