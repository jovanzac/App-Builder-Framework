# Boundaries, contracts, APIs

**Structure**
- Business rules do not import the web framework, the database or an SDK. They get what they need passed in: storage, clock, ids, mail, payment.
- One place wires real parts together. Adapters translate at the edge; they do not call each other.
- Worth it where rules are rich or the outside may change. A thin form over a table does not need it.
- Boundaries follow who owns the data. Two modules writing one table are one module.
- Existing code: take one slice, put a boundary around it, keep the old adapter calling in, test, repeat.

**Contract before both sides**
- One authoritative artifact (OpenAPI, JSON Schema, protobuf, or a shared type when built together). Consumer types are generated from it.
- Start from what the consumer does: which fields it needs, what missing, empty and null each mean, which errors change its behaviour.
- Includes required and optional, enums, errors, ids as strings, versioning. Adding is safe; renaming, removing, narrowing is not.
- Check the provider against it: success, each error, empty lists, nulls. No consumer uses an undocumented field.

**HTTP**
- Nouns, plural. GET safe; PUT and DELETE repeatable; POST takes an idempotency key when repeating would hurt.
- 400/422 bad input with field details, 401 not signed in, 403 not allowed (404 when existence is private), 404, 409 conflict, 429 with Retry-After. Never 200 with an error inside, never 500 for bad input.
- One error shape everywhere, with a stable code. No stack traces or internals.
- Lists are always bounded. Cursor paging when data is large or changing, page numbers for small admin lists.
- Limits on body size, page size, and time. Time out every outgoing call.

**Decisions worth an ADR:** hard to reverse, or someone will ask why. Context, options really considered, choice, what gets worse.
