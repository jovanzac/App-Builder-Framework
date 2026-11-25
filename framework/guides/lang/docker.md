# Containers and infrastructure

**Images:** pinned base (digest for production), small; multi-stage; dependencies copied before source; `.dockerignore`; non-root user; no secrets in layers or build args (use build secrets); one process, as PID 1 that handles signals; `HEALTHCHECK` where the platform uses it; read-only file system when possible.

**Compose:** health-based `depends_on`; named volumes for data; only needed ports, bound to localhost in development; limits; env files not committed; same versions as production.

**Kubernetes:** requests and memory limit; readiness, liveness and startup are different (liveness never checks dependencies); several replicas with a disruption budget and spread; rolling update with surge; graceful stop (`preStop`, grace period); config and secrets mounted, rotated; network policy deny by default; service account with least rights; no `latest`; autoscale on the right signal.

**Infrastructure as code:** remote state, locked; plan reviewed before apply; modules pinned; no hand changes; least-privilege roles; encryption and backups on; deletion protection on data; tags and budgets.

**Pipelines:** actions pinned by commit; least-privilege token; secrets only where needed, never on pull requests from forks; cache keyed by lock file; same artifact promoted; required checks; deployment needs approval from the tier where it matters.

**Network:** TLS everywhere outside; private by default; databases not public; time-outs, retries with jitter, circuit breaking at edges.

**Check:** `docker build`, `hadolint`, image scan, `kubeconform`, `terraform fmt -check`, `validate`, `plan`.
