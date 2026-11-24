# production: public or commercial, failures matter

## Always
- Everything in standard, plus contract, load, accessibility and security tests
- Staging and production, required CI checks, the user approves every merge
- Threat model, SLOs, metrics, runbooks, restore drills, safe migrations, rollback
- Architecture review before planning; security and architecture review per milestone

## Not unless the idea needs it
- Multi-region or active-active, microservices, a custom platform

## Defaults for open questions
- Correct and operable beats quick; every external call can fail and is handled
- Least privilege, data minimised, changes reversible
