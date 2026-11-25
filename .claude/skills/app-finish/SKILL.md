---
name: app-finish
description: Merge finished lanes, run gates, review the group, refresh progress.
disable-model-invocation: true
---
# /app-finish

## Inputs
- **Finds by itself:** finished lanes, conflicts, gates.
- **Needed:** nothing, unless a conflict is a real choice, or the tier is production (a yes per merge).
- **Helpful:** which lanes to leave out.

## Steps
1. `python framework/fw merge` (with IDs if some were named; production: show what is ready, get a yes, then `--approved`).
2. **Not merged:**
   - `conflict`: open only the named files in the lane's worktree. Merge base there, keep both intentions, run `fw gate quick`, commit, merge again. Wording, comments, docs, imports, formatting: just settle it. Only a conflict about what the app does, where both cannot be kept, is the user's choice: show both sides in a few lines, and carry on with the other lanes.
   - `gate`: read the log the script names. A small, certain fix is made in the lane's worktree; otherwise back to a builder through `/app-build`.
   - `evidence`: the criterion is not proven. Back to a builder on the same branch, after `python framework/fw resume <ID> --back` has freed it. `--waive` only with the user's yes.
   - `unfinished`: say what is missing.
   - Base is red: fix that before anything else.
3. **Review.** Personal: when a group's last feature merged, one `reviewer` on the group's merged diff. Standard and up: lanes were reviewed; check that the reports say so, and run the missing ones. Critical and high findings become fixes now (short branch) or features.
4. **Group exit:** check its exit line in `docs/plan.md` against the running app or the tests.
5. `python framework/fw progress` (publish the snapshot if the project uses one).

Never force, never delete an unmerged branch, never edit a gate to pass it.

## Ends with
Merged, not merged and why, review result, group exits. Next: `/app-build`, or `/app-check` when a milestone is complete.
