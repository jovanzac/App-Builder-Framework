# Changing what exists

**Before: the impact**, from real evidence (search, imports, routes, schemas, tests), not folder names. Mark what you could not verify.
- Code: callers, consumers, generated files, dynamic uses (strings, reflection, templates, config).
- Data: schema, old rows, serialised forms, caches, files people already have.
- Interfaces: API, events, CLI, file formats; who depends on them.
- Tests that should prove it, and the ones that will change on purpose.
- Order of release, time both versions run, how to go back, what cannot be undone.

**Refactor: behaviour stays.** Tests green first; where they are thin, pin today's behaviour (including the odd parts) with tests. Small steps, green after each, committed separately from behaviour changes. No test is changed to fit, except for names that moved.

**Remove:** prove it unused (search names as text too, public surface, scheduled jobs, config, history). One kind at a time: dependencies, exports, files, duplicates. Test and commit after each.

**Replace big things in slices:** put a boundary around the old, route one path to the new, compare, widen, delete the old. No long-lived half state.

**Old code has reasons.** Read its history before calling something wrong; keep the fix for the odd case you do not understand until you do. Follow its conventions; find them by reading three similar files.

**After:** compare the diff with the impact you wrote. Anything extra is undone or explained. Every caller found was checked.
