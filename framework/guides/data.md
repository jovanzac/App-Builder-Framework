# Data, concurrency, migrations

**Schema**
- The database holds the invariants: NOT NULL, UNIQUE, CHECK, foreign keys, exclusion. Code checks are for good messages.
- Money as integer minor units or numeric. Times with zone, stored UTC; keep the zone name when local time matters (recurring events, opening hours). Ids bigint identity or UUIDv7.
- Index what you filter and join on, and foreign keys. Composite: equality first, then range. Check the plan on realistic size.

**Two at once**
- Assume every read-then-write races. Use a constraint, one atomic statement, a lock taken in a fixed order, or a version column. "Check, then insert" is a bug.
- Short transactions, no network call inside one. Retry serialization failures and deadlocks, bounded.
- SQLite: one writer. `BEGIN IMMEDIATE` before read-then-write, busy timeout, WAL; foreign keys are off until switched on per connection; a connection belongs to one thread.
- Queues: claim rows with `FOR UPDATE SKIP LOCKED` or an equivalent; jobs can run twice, so make them idempotent.
- Files: write to a temporary file in the same folder, flush and fsync, replace atomically. Appending logs: expect a torn last line.

**Queries:** always parameters. No query in a loop. Batch writes. Bounded results.

**Migrations**
- Forward only once deployed, never edited afterwards. Schema change and data backfill are separate steps.
- New version and old version run together: add, backfill, switch, remove later. Rename is add plus copy plus drop.
- New NOT NULL needs a default or a backfill first. Build indexes without locking writes. Try it on realistic size.

**Backup** is real once a restore was done.
