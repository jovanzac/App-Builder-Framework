# realtime: people or systems see changes at once
poc: one server process.
- Reconnect with backoff, resume from the last seen event, and catch up from storage; duplicates and wrong order are harmless
- Permissions checked when subscribing and when sending; slow readers are limited or dropped; heartbeats
- Several server processes: how events reach all of them. Presence expires on its own
- Latency target with a number, measured under the expected load
