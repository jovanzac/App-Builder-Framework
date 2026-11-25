# SQL and data stores

See `data.md` first.

**Query traps:** NULL compares to nothing, `NOT IN` with NULL finds none (use `NOT EXISTS`); integer division; `BETWEEN` on timestamps; outer join undone by `WHERE`; `COUNT(col)` skips NULL; `GROUP BY` fan-out doubling sums; implicit casts that skip indexes; function on an indexed column; `SELECT *`; `OFFSET` deep pages; `ORDER BY` missing with `LIMIT`; `LIKE '%x'`; correlated subquery per row; string-built SQL.

**PostgreSQL:** `timestamptz`, `text`, `numeric`, `bigint` identity, `jsonb` only for real variety; partial and covering indexes; `EXCLUDE` for overlaps; `ON CONFLICT`; `FOR UPDATE SKIP LOCKED`; advisory locks; `CREATE INDEX CONCURRENTLY`; `lock_timeout` in migrations; `NOT VALID` then `VALIDATE`; row security with indexed policy columns; pool size; vacuum on hot tables; `EXPLAIN (ANALYZE, BUFFERS)`.
**MySQL:** InnoDB, `utf8mb4`, strict mode; gap locks and deadlocks: short transactions, retry; repeatable read surprises; online DDL; collation equality; `datetime` has no zone.
**SQLite:** WAL, `busy_timeout`, `foreign_keys=ON` per connection, `BEGIN IMMEDIATE`, `STRICT` tables, one writer; not on network drives; back up with the API, not by copying.
**Redis:** lifetime on every key; no `KEYS`; pipelines; atomic by Lua or `SET NX PX` with a token; locks expire, so fence; eviction policy chosen; memory bounded; streams over lists for work that must not be lost; it may lose the last second.
**Prisma and other ORMs:** look at the SQL; select fields; transactions for multi-step; migrations reviewed by hand; one client per process; connection limits on serverless.

**Check:** migrate up on a copy of realistic size, `EXPLAIN` on new queries, linter (`squawk`, `sqlfluff`) when available.
