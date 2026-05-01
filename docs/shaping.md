---
shaping: true
---

# HN News Digest CLI — Shaping

## Requirements (R)

| ID   | Requirement | Status |
|------|-------------|--------|
| R0   | Fetch the top 10 Hacker News posts from the last 48 hours | Core goal |
| R1   | LLM digest (chunk) | Core goal |
| R1.1 | Summarize the post content and top comments | Core goal |
| R1.2 | Include a skeptical perspective on the post's claims | Core goal |
| R1.3 | Summarize what the community is discussing | Core goal |
| R2   | CLI accepts `--language <code>` to translate all output (e.g. `zh-tw`) | Core goal |
| R3   | TUI opens immediately; each post shows a loading indicator while its digest is in progress | Core goal |
| R4   | TUI supports keyboard navigation between titles and drilling into a post's full digest | Core goal |
| R5   | Digests cached locally for 24 hours; a cache hit skips the LLM call | Core goal |
| R6   | TUI is clean and user-friendly | Must-have |
| R7   | Python implementation with proper tests | Must-have |
| R8   | Uses OpenAI-compatible API protocol (configurable base URL + API key) | Must-have |

---

## A: Textual async TUI ✅ Selected

| Part | Mechanism |
|------|-----------|
| A1 | HN fetch: `httpx` async calls at startup — `/beststories` top 10, filter by `time >= now - 48h`, fetch post + top-level comments only (capped at 30) |
| A2 | LLM digest: one `asyncio` task per post, `openai` SDK with custom `base_url`, structured prompt → summary / skeptical view / community thread |
| A3 | Translation: `--language` flag appended as instruction in the system prompt |
| A4 | Cache: JSON files in `~/.cache/hn-digest/YYYY-MM-DD/<post_id>.json`; loaded at startup before firing tasks |
| A5 | TUI: `textual` app — `ListView` of 10 titles with reactive loading/done state; detail pane renders digest on selection |

---

## Fit Check

| Req  | Requirement | Status | A |
|------|-------------|--------|---|
| R0   | Fetch top 10 HN posts from last 48 hours | Core goal | ✅ |
| R1.1 | Summarize post content and top comments | Core goal | ✅ |
| R1.2 | Skeptical perspective on the post | Core goal | ✅ |
| R1.3 | Community discussion summary | Core goal | ✅ |
| R2   | `--language` flag translates all output | Core goal | ✅ |
| R3   | TUI opens immediately with per-post loading indicators | Core goal | ✅ |
| R4   | Keyboard nav between titles; drill into digest | Core goal | ✅ |
| R5   | 24-hour local digest cache | Core goal | ✅ |
| R6   | Clean, user-friendly TUI | Must-have | ✅ |
| R7   | Python with proper tests | Must-have | ✅ |
| R8   | OpenAI-compatible API (configurable base URL + key) | Must-have | ✅ |

---

## Detail A: Concrete Affordances

### UI Affordances

| Affordance | Type | Place | Wires Out |
|------------|------|-------|-----------|
| Title row (×10) | Display | List Screen | — |
| Loading indicator (×10) | Display | List Screen | ← DigestWorker reactive state |
| j / k or ↑ / ↓ | Key | List Screen | → move highlight |
| Enter | Key | List Screen | → push Detail Screen |
| q | Key | List Screen | → quit app |
| Digest content panel | Display | Detail Screen | ← selected post digest |
| ↑ / ↓ or j / k | Key | Detail Screen | → scroll digest |
| Esc / q | Key | Detail Screen | → pop back to List Screen |
| o | Key | Detail Screen | → open HN post URL in browser |

### Non-UI Affordances

| Affordance | Type | Wires Out |
|------------|------|-----------|
| Config Loader | Service | loads `.env` (via `python-dotenv`); reads `GEMINI_API_KEY`, `GEMINI_BASE_URL` → DigestWorker; `.env` is gitignored |
| HN API Client | Service | GET `/beststories` + filter 48h → fetches post + top-level comments only (capped at 30) → PostStore |
| PostStore | Reactive state | holds list of 10 posts (title, url, score, status: loading/done/cached) |
| DigestWorker (×N) | Async task | fires once per uncached post; calls LLM → writes CacheStore → updates PostStore |
| CacheStore | File store | `~/.cache/hn-digest/YYYY-MM-DD/<post_id>.json`; read at startup, written on digest complete |
| Translation Injector | Helper | appends `"Respond in <lang>"` to system prompt when `--language` is set |

### Wiring by Place

```
Startup
  ConfigLoader → [GEMINI_BASE_URL, GEMINI_API_KEY from .env] → DigestWorker
  CacheStore   → [cached digests]    → PostStore (status: cached)
  HNClient     → [post metadata]     → PostStore (status: loading for uncached)
  HNClient     → [post + comments]   → DigestWorker (one task per uncached post)
  DigestWorker → [digest complete]   → CacheStore.write()
  DigestWorker → [digest complete]   → PostStore.update(status: done)

List Screen
  PostStore    → [reactive]          → Title rows + Loading indicators re-render
  j/k / ↑/↓   →                     → highlight moves
  Enter        →                     → push Detail Screen (selected post)
  q            →                     → app.exit()

Detail Screen
  PostStore    → [selected digest]   → Digest content panel renders
  ↑/↓ / j/k   →                     → scroll digest panel
  Esc / q      →                     → pop to List Screen
  o            →                     → webbrowser.open(post.url)
```

### Cache file schema

```json
{
  "post_id": 12345,
  "title": "...",
  "url": "...",
  "score": 312,
  "fetched_at": "2026-05-01T10:00:00Z",
  "digest": {
    "summary": "...",
    "skeptical_view": "...",
    "community_discussion": "..."
  }
}
```
