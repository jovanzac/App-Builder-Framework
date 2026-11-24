# Web app and database

| poc | personal | standard | production |
|---|---|---|---|
| Local, or one free app host | One small server with compose, or free app tier + managed database | Managed app platform + managed Postgres + CI | Containers on a managed platform, database with failover, infrastructure as code |

Features must respect: config from the environment; health endpoint; migrations run before the new version and work with the old one; no local disk for lasting data (unless one server with a backed-up volume); time zones stored as UTC.
User's to-dos: host account, database, domain, email sender if it sends mail, backup location.
Rollback: previous image or build; migrations are forward-only, so each must tolerate the previous version.
Verify: health, sign-in if any, one write and read back, error tracker receives a test event.
Watch out: free tiers sleep, expire or delete idle databases. Check today's terms.
