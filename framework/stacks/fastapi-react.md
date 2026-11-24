# FastAPI and React

Fits: rich client with its own API, Python on the server.
Skeleton: `apps/api` from the python recipe plus `uv add fastapi`; `apps/web` from `npm create vite@latest` (react-ts). Check current docs first.
Layout: `apps/api/src/<app>/<module>/` (router, service, models) and `apps/web/src/modules/<module>/` (screens, api, strings). Routers and routes are found per module, not listed in one file. Client types are generated from OpenAPI.

Gates:
```json
{"quick": ["cd apps/api && uv run ruff check && uv run pyright && uv run pytest -q -m \"not integration\"", "cd apps/web && npm run lint && npx tsc --noEmit && npx vitest run"],
 "affected": ["cd apps/api && uv run pytest -q -m integration"],
 "full": ["cd apps/api && uv run ruff check && uv run pyright && uv run pytest -q", "cd apps/web && npm run lint && npx tsc --noEmit && npx vitest run && npm run build", "cd apps/web && npx playwright test"]}
```
Hotspots: generated API client (`regenerate`), `uv.lock` and `package-lock.json` (`relock`), migrations: timestamped names and a command that re-points the head.
Rules to distil: server decides permissions; no fetch in components; errors and empty states on every screen.
