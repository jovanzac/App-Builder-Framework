# Python

**Do:** type hints on public functions, checked strictly; dataclasses (frozen) or pydantic at edges; enums; `pathlib`; context managers; explicit `encoding`; `logging` with context; generators for streams; `uv` or the project's tool.

**Traps**
- Mutable defaults; returning or keeping a caller's or your own mutable list or dict (copy at the edge); late-binding closures in loops; changing a list while iterating; a generator consumed twice; `is` for values.
- `except Exception: pass`; lost cause (`raise X from e`); `finally` with `return`; `dict.get(k, default)` does not cover a present None; assert for validation (removed with -O).
- `bool` is an int; float for money; naive datetimes, `utcnow`; `zoneinfo` gaps and folds: `fold`, and check a local time exists.
- `re`: `$` matches before a final newline, `\d`, `\w`, `isdigit` take non-ASCII; use `fullmatch` and `[0-9]`.
- `subprocess` with `shell=True`; `pickle`, `yaml.load`, `eval` on outside data; `zipfile`/`tarfile` escape (use a filter); temp files with fixed names; `random` for secrets (use `secrets`), `==` for digests (use `hmac.compare_digest`).
- sqlite3: one connection per thread, `PRAGMA foreign_keys=ON`, explicit transactions, `isolation_level=None` with `BEGIN IMMEDIATE`, busy timeout, rows closed.
- Threads: check-then-act on dicts; module state. Processes on Windows re-import main.
- asyncio: blocking call in a coroutine; task without a reference; swallowed `CancelledError`; no time-out; sharing a session across loops.

**FastAPI:** async endpoints must not block (use `def` or a thread); dependencies for auth and sessions; separate in and out models, no ORM object returned; `lifespan` for resources; errors by handler; narrow CORS.
**Django:** `select_related`/`prefetch_related`; `F()` and `select_for_update` for races; queryset filtered by owner; forms or serializers validate; no logic in signals; migrations reviewed; `transaction.on_commit` for side effects.

**Tests:** pytest; fixtures over setup; `parametrize` edges; `hypothesis` for rules; `tmp_path`, `monkeypatch`; freeze time; real database for queries.
**Check:** `ruff format --check`, `ruff check`, `pyright` or `mypy --strict`, `pytest -q`, `pip-audit`.
