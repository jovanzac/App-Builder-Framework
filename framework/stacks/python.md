# Python service or CLI

Fits: APIs, jobs, bots, tools, data and ML work.
Skeleton: `uv init --package`, then `uv add --dev ruff pyright pytest`. Check each tool's current docs first.
Layout: `src/<app>/<module>/`, each module with its own `cli.py` or routes, found by scanning the package instead of a shared list. Tests in `tests/<module>/`.

Gates:
```json
{"quick": ["uv run ruff format --check", "uv run ruff check", "uv run pyright", "uv run pytest -q -m \"not integration\""],
 "affected": ["uv run pytest -q -m integration"],
 "full": ["uv run ruff check", "uv run pyright", "uv run pytest -q"]}
```
Hotspots: `[{"glob": "uv.lock", "do": "relock", "run": "uv lock"}]`
Rules to distil: type hints on public functions; pathlib; explicit encoding; no work at import; errors carry context.
Watch out: pytest exits 5 when a marker selects no tests, so add one integration test in M0.
