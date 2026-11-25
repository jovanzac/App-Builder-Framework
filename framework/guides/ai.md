# Features that call a model

**Decide it needs one.** A rule, a query or a parser is cheaper, testable and explainable. Try rules first for regular text; use a model for what is left.

**Evaluation is the test suite.** 20 to 50 real cases with expected properties before tuning: correct, grounded, format, refusals, harmful, cost, time. Code graders where possible, a model judge with a rubric otherwise, checked against a human. Run several times; report how often it passes. Every bug in use becomes a case. Runs on each prompt, model or retrieval change.

**Prompts** live in files with versions. Say the role, task, limits and output shape; give examples of the hard cases. Structured output is validated against a schema, with one repair attempt, then a fallback.

**Failure is normal:** time-out, rate limit (back off with jitter), refusal, cut-off, malformed, wrong. The user sees something sensible each time; confidence is not invented.

**Retrieval:** chunk by meaning, keep source and date; hybrid search and reranking before bigger models; filter by the user's permissions before the model sees anything; cite; say "not found". Measure retrieval and answer separately. Re-index on change; no stale or deleted content.

**Agents and tools:** few tools, clear names, strict schemas, useful errors, bounded output. Step, time and cost limits. Side effects need confirmation or undo; the least privilege that works; idempotent.

**Untrusted text** (users, pages, documents, tool results) can carry instructions. It is marked as data, never gains rights, never reaches tools, queries, HTML or links unchecked. Secrets and other users' data are not in the context to leak. Test with attacks.

**Cost:** the smallest model that passes the evaluation; stable prefix first so caching works; cap per user, per day, and alert. Log versions, tokens, latency and outcome, without personal content.

**Model names, limits and prices** are looked up, not remembered.
