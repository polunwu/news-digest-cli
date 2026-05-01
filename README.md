# HN News Digest CLI

Fetches the top 10 Hacker News posts from the last 48 hours and generates an LLM digest for each — summary, skeptical view, and community discussion — in a keyboard-driven TUI.

## Demo

![List view](assets/images/list_view.png)

![Detail view](assets/images/detail_view.png)

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- A Gemini (or any OpenAI-compatible) API key

## Setup

```bash
# 1. Install
uv sync

# 2. Configure
cp .env.example .env
# Edit .env and fill in GEMINI_API_KEY and GEMINI_BASE_URL
```

## Usage

```bash
# English (default)
uv run hn-digest

# Translated output
uv run hn-digest --language zh-tw
uv run hn-digest --language ja
uv run hn-digest --language es
```

## Keyboard shortcuts

**List view**

| Key              | Action      |
| ---------------- | ----------- |
| `j` / `↓`        | Move down   |
| `k` / `↑`        | Move up     |
| `→` / `Enter`    | Open digest |
| `q`              | Quit        |

**Detail view**

| Key          | Action                   |
| ------------ | ------------------------ |
| `←` / `Esc`  | Back to list             |
| `o`          | Open post URL in browser |

## Running tests

```bash
uv run pytest
```

## How it works

1. Fetches `/beststories` from the HN API and filters to posts within the last 48 hours.
2. Loads any cached digests from `.cache/YYYY-MM-DD/` in the current directory.
3. Launches the TUI immediately — cached posts show right away, others show a loading indicator.
4. Fires one async LLM task per uncached post; the list updates as each digest completes.
5. Finished digests are saved to the cache (valid for the rest of the day).
6. When `--language` is used, titles are translated and shown alongside the original. Each language is cached separately — switching languages regenerates only what's missing.
