# offline: works without a connection
poc: one device, no sync.
- The local store is what the interface reads; writes queue, survive restart, and sync later
- Conflict rule decided per kind of data before building (last writer, merge, ask), and shown to the user where it matters
- Sync is idempotent, resumable, ordered where needed; clocks are not trusted; tests run with a dropped, slow and duplicated network
- Old app versions and old local data migrate
