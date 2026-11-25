# Language traps

Starting points for `stack-<name>.md`; check current docs. Follow the project's own style first.

**Python:** no mutable default arguments; narrow `except`, `raise … from`; context managers; explicit `encoding`; `pathlib`; aware datetimes and `zoneinfo`; `Decimal` or ints for money; `subprocess` with a list; `isdigit` and `\d` accept non-ASCII, `$` matches before a final newline (use `fullmatch`); bool is an int; generators are used once; no blocking call in async code.
**TypeScript/JavaScript:** strict on, no `any` at boundaries (parse unknown input); `===`; await or handle every promise, `Promise.all` fails fast; `??` not `||` for defaults; no float money; dates with zone; `sort` mutates and compares as text; abort stale fetches; no secrets in client code.
**React/Next:** effects for outside systems only, with clean-up; derive instead of copying state; stable keys; server components by default, validate and authorise inside each server action.
**Kotlin/Android:** no `!!`; structured concurrency, no GlobalScope; state hoisted and immutable; lifecycle-aware collection; nothing slow on main; survive process death.
**Go:** check every error, wrap with `%w`; context first and honoured; goroutines have an end; close bodies; no copying locks; run the race detector.
**Rust:** no `unwrap` on outside input; errors with context; no lock held across await; keep `unsafe` small and explained.
**Java/C#:** immutability, no swallowed interrupts, dispose resources, async all the way, `BigDecimal`/`decimal` for money.
**Swift:** no force unwrap; actors for shared state; UI on main; avoid retain cycles.
**SQL:** see `data.md`. NULL is not equal to anything; `NOT IN` with NULL finds nothing; integer division.
**Shell:** quote; `set -euo pipefail`; no parsing of `ls`.
