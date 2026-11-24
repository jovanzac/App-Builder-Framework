# Static or client-only

Fits: no server state, or only third-party APIs safe to call from a browser.
| poc | personal | standard | production |
|---|---|---|---|
| Local, or a free static host | Free static host | Static host + CDN, previews | + staging |

Features must respect: no secrets in the bundle; works under a sub-path if the host needs it; cache-busted assets.
User's to-dos: host account, domain (optional).
Rollback: redeploy the previous build. Verify: load the live URL, one core action, no console errors.
