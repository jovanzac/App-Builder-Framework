# Release and operation

- Same artifact through every environment; configuration from the environment, checked at start, missing value stops it with a clear message.
- Health: alive (process) and ready (can serve, dependencies reachable) are different checks. Shut down gracefully.
- Images: pinned base, multi-stage, non-root, no secrets in layers, only what runs.
- Pipeline: lint, types, tests, build, deploy, smoke. Required before merge from standard up.
- Rollout: rolling by default; blue-green when a switch must be instant; canary when a mistake is costly. Old and new run at once, so schema and API must suit both.
- Rollback: previous artifact kept and tried; data changes are not undone by it; risky parts behind a switch.
- See it: structured logs with a request id, errors reported, latency, traffic, errors, saturation. Alert on what users feel, with an owner and a runbook.
- Backups automatic, off the machine, restored once for real. Costs capped with an alert. Certificates, domains and tokens that expire are on a list.
