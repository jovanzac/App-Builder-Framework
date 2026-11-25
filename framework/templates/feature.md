---
id: MOD-01
title: Short title
module: mod            # its folder under docs/modules
status: planned        # planned | in-progress | done | dropped
group: BG-1
size: M                # S | M | L
care: []               # critical, novel, signature
deps: []
touches: [mod]         # modules or files; lanes that share one do not run together
track:                 # only in very large products
covers: []             # success criteria from the brief, such as SC-1
---
## Goal
Two sentences: what changes for whom, and what is not included.

## Acceptance criteria
- AC-1 [test] Given …, when …, then …

## Notes
What the builder could not guess. Links, not copies.

## Questions

## Evidence
For [measure] and [judge] only, one line each, such as `AC-2: 180 ms p95, docs/evidence/…`.
[test] criteria are proven by a test named after them, such as `test_mod_01_ac_1_…`.
