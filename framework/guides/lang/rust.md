# Rust

**Do:** make invalid states unrepresentable (enums, newtypes, builders that check); `&str`/`&[T]` in, owned out; `thiserror` in libraries, `anyhow` with context in applications; iterators; `From`/`TryFrom`; small `unsafe` with `// SAFETY:`.

**Traps**
- `unwrap`, `expect`, indexing, integer overflow or `as` narrowing on outside input (`get`, `checked_*`, `try_from`).
- `let _ =` hiding a `Result`; errors without context; `Box<dyn Error>` in a library; `panic!` across FFI.
- Clone to please the borrow checker; needless `Arc<Mutex>`; `Rc` cycles (use `Weak`); long-lived borrow that a smaller scope fixes.
- Async: blocking (`std::fs`, `std::sync` lock, heavy work) on the runtime (`spawn_blocking`); lock held across `.await`; cancellation losing state in `select!`; unbounded channels; tasks never joined; no time-out.
- Locks in different orders; poisoning ignored without thought; atomics with the wrong ordering.
- SQL by `format!` (bind); `Command` with a shell; path traversal (canonicalise, prefix check); deserialising without size and depth limits; secrets in `Debug`.
- Feature flags that are not additive; public types that leak dependencies (semver).

**Tests:** unit beside code, `tests/` for the public surface, doc tests that compile, `proptest` for rules, `loom` for concurrency, `cargo fuzz` for parsers, `miri` with unsafe.
**Check:** `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`, `cargo audit` or `cargo deny`.
