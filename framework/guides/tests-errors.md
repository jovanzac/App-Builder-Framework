# Tests and errors

**Test first**
- See it fail for the right reason (not an import error alone) before writing the code. Bugs get a failing test first.
- Test what a user or caller can observe. Break the code on purpose: a test that stays green is not testing.
- Walk the edges of each criterion: empty, one, many, zero, negative, largest, duplicate, unicode, whitespace, wrong type, missing, unordered, twice, at the same time, failing halfway.
- Rules with many inputs: check a property over many generated cases (sums match, round trip, order does not matter) beside named examples.
- Real database and real files in integration tests. Fake only what is slow, costly or not yours, at the boundary.
- No sleeping, no shared state, no real clock or network: pass in the clock and random seed.
- Concurrency criteria are tested with real parallel threads or processes, many rounds.

**Errors**
- Decide for each failure: handle, retry (bounded, with backoff, only if safe to repeat), or let it surface with context. Nothing is swallowed.
- Suspect: empty catch, catch-all, a default that hides a failure, `[]` or `null` for "it broke", log-and-continue, lost cause.
- Failure halfway leaves things as before, or finishes on retry.
- Messages say what went wrong and what to do; for people, without internals; in logs, with ids and without secrets.
- Validate at the edge, once, strictly; inside, trust types. Reject rather than guess.
- Every outside call has a timeout. Clean up in `finally` or its equivalent.
