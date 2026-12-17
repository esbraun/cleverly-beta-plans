# X141 F2 stage C: C2 timings (2026-12-17)

Code: cleverly-tmle `claude/x141-f2c` at 4808391c (stage C on stage B). Machine: 4-core cloud
container, Intel Xeon 2.1 GHz. Harness: audit harness point law, p = 20, binary outcome, learner
L0 (least squares, logistic), one cold fit, `threads_per_fit=1` unless noted. Times are the
`fit0` stage; peak RSS is the harness's (parent and workers).

| cell | n_jobs | route | fit | peak RSS | estimate |
| --- | --- | --- | --- | --- | --- |
| 10,000 x 20 cv | 1 | serial | 518 s | 1,044 MiB | 0.1563088237 |
| 10,000 x 20 cv | 4 | selections, 4 | 237 s | 3,722 MiB | same bits |
| 10,000 x 20 pooled | 1 | serial | 106 s | 896 MiB | 0.1563287458 |
| 10,000 x 20 pooled | 4 | fold paths | 80 s | 2,693 MiB | same bits |
| 100,000 x 20 cv | 1 | serial | 954 s | 1,216 MiB | 0.1539570648 |
| 100,000 x 20 cv | 4 | selections, 4 | 460 s | 3,520 MiB | same bits |
| 100,000 x 20 cv, threads_per_fit=4 | 1 | serial | 810 s | 1,181 MiB | 0.1539404587 (other threads, other bits) |

Against X141's bars: 10,000 x 20 (300 s) is met with `n_jobs=4` (237 s), not serially (518 s);
100,000 x 20 (900 s) is met with `n_jobs=4` (460 s) and nearly serially (954 s). Per Eric's
choice (2026-12-17) the docs state these times (`docs/technical-reference/adaptive-tmle.md`,
"Memory and run time").

## Default fit identity (plan section 4)

A 1-in-50 shard of both C1 studies on stage C (4808391c, `n_jobs=1`) against stage B's
pre-flight shard (bb54610e, `f2/c1b/`): trial 952 of 952 and selective 96 of 96 complete and
matching the dense hook, and every column of `rows.parquet` (estimates, intervals, standard
errors, selections) bitwise equal; only the three timing columns differ. The registered studies
need no rerun for stage C.
