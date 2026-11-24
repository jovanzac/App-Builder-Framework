# Next.js

Fits: web app where pages, server code and one deployable belong together.
Skeleton: `npx create-next-app@latest` (TypeScript, app router). Check current docs first.
Layout: `src/modules/<module>/` holds logic, queries, components and strings; `src/app/<route>/` stays thin and calls it. No shared barrel files.

Gates:
```json
{"quick": ["npm run lint", "npx tsc --noEmit", "npx vitest run"],
 "affected": ["npx vitest run --project integration"],
 "full": ["npm run lint", "npx tsc --noEmit", "npx vitest run", "npm run build", "npx playwright test"]}
```
Hotspots: `[{"glob": "package-lock.json", "do": "relock", "run": "npm install --package-lock-only"}]`; migrations timestamped.
Rules to distil: server components by default; validate at every server action; secrets only in server modules.
