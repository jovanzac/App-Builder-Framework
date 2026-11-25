# Performance

**Before touching it:** the operation, the number wanted, a correctness check that stays green, a realistic input, and today's number measured the same way (several runs, median and worst). Profile; do not guess.

**Loop:** one hypothesis, one change, same input, compare. Keep it only if faster beyond noise and still correct. Stop at the target. Record baseline, winner and command as `[measure]` evidence.

**Where it usually is:** the same query or request in a loop; no index; everything loaded to use a little; quadratic scans (use a map or set, sort once); chatty calls in sequence that could be batched or parallel; work repeated that could be cached; blocking the main or event thread; growing without bound (lists, caches, listeners, logs); serialising too much; cold start.

**Cache** only with an answer to: key, lifetime, invalidation, size bound, stampede, and what a wrong hit costs.

**Parallel** only with bounded workers, back-pressure, cancellation, and results independent of order.

**Large data:** stream, page, chunk with checkpoints; constant memory; resumable; idempotent writes. Load in bulk with indexes after.

**Latency:** budget per step, time out below the caller's, hedge or degrade, shed load early. Judge p95 and p99, under realistic concurrency, warm and cold.

**Front end:** see `interface.md`. **Scale limits** are written down: at which size does this stop working, and what then?
