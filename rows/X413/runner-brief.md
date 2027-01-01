# X413 caution counts

Place: Google

The reviewed design has 25 one-visit laws including F16, nine several-visit laws and three clustered laws. R6491 covers both means and their difference. The design and the repaired code are [cleared](build-review-2b.md): run at `d78172a3` of `codex/x413-repair`, and at no other revision. Publish the record only with its artifacts and documentation.

Run a single worker with OpenBLAS, MKL and OpenMP threads set to one. Use the locked environment at the reviewed revision. Run from the library root with `python -m tests.studies.caution_counts counts.sqlite`. One law per shard in declaration order. Resume the same ledger with the same command and revision. Preserve SQLite state and stdout. Export the samples table in law and draw order. It holds both pre-merge readings by place, limit sizes, and the fitted marks. Keep refusals in the denominator. Check progress and cumulative CPU from the ledger at least every 20 minutes. Stop at 15 CPU-hours across all shards, including interrupted workers. Never replace a key or run another study.

The roots for one, several and clustered fits are 41327143, 41386259 and 41391367 respectively. Use named_seed with the law and zero-based draw. No comparator. No local run. Expect about seven CPU-hours at screen speeds. Each fit requests the two means and their difference. The level and rule use population means 0.355 and 0.33 and a zero treatment reference with risk 0.3 for everyone. Fit cell means and shares with limits 0.0001 and 1. Use each mean’s own curve. Other truths use analytic means, deterministic normal integration or the clustered design's exact truth.

For each estimate take the first 2,000 shown intervals without poor_overlap, stopping at all three prefixes or 10,000 draws. Require 1,766 covers. A shorter prefix is inconclusive and needs at most 4% silent misses among all draws. Missing counts or no shown intervals fail. Sound cases must fire in at most 10% of draws per estimate. F16 stays outside every gate. An incomplete law at the CPU stop has no reading and fails its kind.

Before interpreting anything, verify that forcing silence fails protection for at least one estimate of each listed law (G1–G5 and R6491, V5 and N2, and never in k3_l3_none_end), and forcing the mark fails quiet in each kind. Otherwise stop without a reading. On failure suppress only poor_overlap for that kind and use the sentence of section 2a point 4. Do not tune or rerun. Return the ledger, per-estimate tables, control outcomes, CPU accounting and revision for independent review.
