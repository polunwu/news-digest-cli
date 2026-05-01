---
slicing: true
---

# HN News Digest CLI — Slices

Build order: 1 → (2, 3, 4 in parallel) → (5, then 6) → 7 → 8 → 9 → 10; tests (11) run alongside 2–6.

---

## Task 1 — Scaffold project structure ✅
- [x] `pyproject.toml` with deps: `httpx`, `openai`, `textual`, `python-dotenv`, `pytest`
- [x] `src/hn_digest/` package with `__init__.py`
- [x] `.env.example` with `GEMINI_API_KEY=` and `GEMINI_BASE_URL=`
- [x] `.gitignore` excluding `.env` and `__pycache__`

## Task 2 — Implement ConfigLoader ✅
- [x] `config.py` loads `.env` via `python-dotenv`
- [x] Exposes `GEMINI_API_KEY` and `GEMINI_BASE_URL` as typed values
- [x] Raises a clear error if either value is missing

## Task 3 — Implement HN API client ✅
- [x] `hn_client.py` with async `httpx` calls
- [x] GET `/beststories`, filter by `time >= now - 48h`, take top 10
- [x] Fetch each post's detail + top-level comments capped at 30
- [x] Return typed dataclasses/models (`Post`, `Comment`)

## Task 4 — Implement CacheStore ✅
- [x] `cache.py` reads/writes `~/.cache/hn-digest/YYYY-MM-DD/<post_id>.json`
- [x] `get(post_id)` → returns cached digest dict or `None`
- [x] `set(post_id, data)` → writes to disk
- [x] Schema: `{ post_id, title, url, score, fetched_at, digest: { summary, skeptical_view, community_discussion } }`

## Task 5 — Implement DigestWorker ✅
- [x] `digest.py` with async function per post
- [x] Calls OpenAI-compatible API via `openai` SDK with `base_url` from ConfigLoader
- [x] Structured prompt returns `summary`, `skeptical_view`, `community_discussion`

## Task 6 — Implement TranslationInjector ✅
- [x] Helper in `digest.py` (or alongside it)
- [x] Appends `"Respond in <lang>"` to system prompt when `--language` is set
- [x] No-op when language is not provided

## Task 7 — Implement PostStore reactive state ✅
- [x] `store.py` holds list of 10 `Post` objects
- [x] Each post tracks `status`: `loading` | `done` | `cached`
- [x] Methods: `update_status(post_id, status)`, `update_digest(post_id, digest)`
- [x] Observable/reactive so TUI widgets can re-render on change

## Task 8 — Build TUI — List Screen ✅
- [x] `app.py` with `textual` app class
- [x] 10 title rows, each with spinner (loading) or checkmark (done/cached)
- [x] Keybindings: `j`/`k` or `↑`/`↓` move highlight, `Enter` pushes Detail Screen, `q` quits
- [x] Reactively re-renders from PostStore

## Task 9 — Build TUI — Detail Screen ✅
- [x] Detail Screen in `app.py` renders selected post digest
- [x] Shows `summary`, `skeptical_view`, `community_discussion` sections
- [x] Keybindings: `↑`/`↓` or `j`/`k` scroll, `Esc`/`q` pops back, `o` opens URL in browser

## Task 10 — Wire CLI entrypoint ✅
- [x] `main.py` (or `__main__.py`) as entrypoint
- [x] `argparse` for `--language <code>`
- [x] Startup sequence: load config → load cache → fetch HN posts → launch app → spawn DigestWorker tasks for uncached posts

## Task 11 — Write tests ✅
- [x] HN client: mock `httpx`, verify 48h filter and 30-comment cap
- [x] CacheStore: read hit, read miss, write
- [x] DigestWorker: mock openai call, assert prompt contains all three sections
- [x] TranslationInjector: assert language string appended, no-op when absent
