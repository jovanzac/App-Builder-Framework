# Debugging

1. **Read the whole error**, first cause first. Reproduce it with the smallest command; turn it into a failing test.
2. **What changed?** `git log -p` on the file, `git bisect` when it used to work. Check the obvious: right directory, branch, file, version, stale build, cached state.
3. **One hypothesis**, written as "if X, then Y would show". Run the one experiment that could prove it wrong. Change one thing at a time.
4. **Follow the value**: where was it last right, where first wrong? Halve the distance. Print real values at boundaries; do not reason about what they must be.
5. **Fix the cause**, not the place it surfaced. Ask why the tests missed it, and where else the same mistake lives; search for it.
6. **Prove it**: the new test fails without the fix. Remove the probes.

7. **Sweep.** Before finishing a fix, read every function of the affected module once with fresh eyes: the same mistake, and missing, empty, null, repeated and damaged input. A bug report is a sample, not the list. Keep what worked: compare old and new behaviour on ordinary input, and do not fix by removing a feature.

**Builds and types:** fix the first error, rerun, repeat; later ones are often echoes. Smallest change that is right. Never silence a check, loosen a setting, pin backwards or delete a test to get green. Dependency trouble: read the resolver's message, look at what each side requires, check the lock file is in step.

**Flaky:** time, order, randomness, shared state, real network, leaked resource. Run it alone, in a loop, shuffled. A retry is not a fix.

**Concurrency:** assume the bad interleaving exists; write down who reads and writes what; force it with a barrier or a delay.

**Stuck** (same failure three times, or going in circles): stop. Write down goal, what is known for certain, what was tried, what was assumed. Question the assumption not yet tested. Read the library's source or current docs instead of guessing. Start the suspect part fresh in ten lines. Still stuck: report exactly that, with the notes.
