# Verifying the real thing

**Click paths.** For each control: what does its label promise? Follow the handler in order: what each call reads, writes, resets. Does a later call undo an earlier one? Is the final state the promise? What if it is pressed twice, during loading, after going back, with the previous request still running? Shared state that resets fields it does not own is the usual culprit.

**Journeys end to end**, few and important: the signature, sign-in, pay, save and find again, recover from an error. Through the real interface and real storage. Select by role and label, wait for conditions never for time, own data per test, independent order. A flaky journey is fixed or removed the same day.

**Exploring, twenty minutes with a purpose:** empty, one, thousands; 500 characters, emoji, right-to-left, `<script>`, quotes; zero, negative, huge, decimal comma; yesterday, 29 February, clock change, another zone; offline, slow, reload, back, two tabs, expired session; keyboard only, phone, 200% zoom; no permission, someone else's link.

**Things without a screen:** every command with no input, bad input, `--help`, interrupted halfway, run twice, as a pipe, on an empty and a huge input; exit codes; messages say what to do next.

**After a deploy:** the real address, the real journey, errors and latency for a while, the version that is live.

**Report** what was done, what was seen, and what was not tried. "Should work" is not seen.
