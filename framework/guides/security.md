# Security

**Access:** every entry point decides on the server, deny by default, in one policy. Ownership is checked per object: change the id in the request and see. Lists, exports, search, files, websockets and background jobs too. Never trust a role, price or owner id sent by the client.

**Sign-in**
- Passwords: argon2id, scrypt or bcrypt, per-user salt, compare in constant time. Same answer and similar time for unknown user and wrong password. Rate limit per account and address.
- Sessions: random 128 bits or more, stored hashed, expire, rotate at sign-in, end at sign-out and password change. Cookies HttpOnly, Secure, SameSite; state-changing requests protected against CSRF.
- Tokens: check algorithm, issuer, audience, expiry. Reset and magic links: single use, short, hashed.

**Input to danger:** SQL parameters; no shell, or an argument list; paths resolved and checked to stay inside, including symlinks and absolute paths; HTML escaped by context, no raw insertion of user text; URLs fetched only from allowed hosts, not private addresses, redirects checked; redirects to known targets; never deserialise untrusted pickle, yaml or similar; XML entities off; archive entries cannot escape.
**Uploads:** size cap while reading, type by content, own name, outside the web root, served as a download.

**Money and limits:** amounts from the server; webhooks verified and idempotent; balance changes in one locked transaction; limits on anything anonymous people can trigger, and on cost.

**Secrets and personal data:** from the environment or a store, never in code, logs, errors, URLs, bundles or tests' fixtures from real people. Collect less, say how long, be able to export and erase.

**Platform:** debug off, security headers, narrow CORS, least privilege for database and cloud, pinned dependencies with a known source.

**AI features:** model output and fetched text are untrusted input. Tools get least privilege, side effects need confirmation, spending is capped.

Not findings: example values, checksums with fast hashes, public keys meant to be public.
