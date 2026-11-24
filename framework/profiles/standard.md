# standard: real users, a small team or business

## Always
- Evidence per criterion, integration tests and an end-to-end smoke test; a review per lane
- Enforced module boundaries, decision log per module, ADRs for hard-to-reverse choices
- Hosted CI, previews, backup with a tested restore, structured logs and alerts

## Not unless the idea needs it
- Multi-region, Kubernetes, event sourcing, custom infrastructure
- Formal SLOs, on-call rota, load tests

## Defaults for open questions
- Managed services over self-run ones; boring and reliable within reason
- Hundreds to thousands of users; accessibility basics on every screen
