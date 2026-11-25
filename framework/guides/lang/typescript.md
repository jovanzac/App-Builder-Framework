# TypeScript and Node

**Do:** `strict`, `noUncheckedIndexedAccess`; discriminated unions with exhaustive `never`; `unknown` then narrow; schema parsing (zod or similar) at every edge, types inferred from it; `readonly`; `satisfies`; ESM; branded ids.

**Traps**
- `any`, `as`, `!` used to silence; loosening `tsconfig`; types that lie about `JSON.parse`, `fetch`, env and database rows.
- Floating promise; `async` in `forEach`; `await` in a loop for independent work; `Promise.all` leaving others running; unhandled rejection; try without await (`return p` inside `try`).
- `||` where `??` is meant; `==`; `sort()` as text and in place; `parseInt` without radix; float money; `Date` parsing without a zone, months from 0; big integers in JSON.
- `fetch` does not throw on 500, has no time-out (use `AbortSignal.timeout`), body read once.
- Prototype pollution by merging outside objects; `path.join` with outside input (resolve and check prefix); `child_process.exec` (use `execFile`); regex that backtracks on outside text; `Math.random` for tokens; comparing secrets with `===` (use `timingSafeEqual`).
- Synchronous fs or crypto in a request; event listeners never removed; streams without backpressure or error handlers (use `pipeline`); module state shared between requests.
- Server: body size limit, validation, central error handler, graceful shutdown, no stack to clients. Nest: DTO validation with whitelist, guards deny by default, no request-scoped surprise.
- ORM: N+1, unbounded `findMany`, transactions for multi-step writes, migrations not `push` in production.

**Tests:** Vitest or the project's runner; behaviour over implementation; fake timers; MSW at the network; type tests for public types; no snapshot walls.
**Check:** `tsc --noEmit`, eslint with `no-floating-promises`, `vitest run`, `npm audit --omit=dev`.
