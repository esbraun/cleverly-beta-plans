# Reading of the replay of registered studies

2026-12-31, at cleverly-tmle `fcae02df`, by X395's plan reviewer. **No verdict of a registered study changes, and none needs a rerun for this rule.**

The replay covers all thirty candidates: two studies and part of a third in [probes/audit2.md](../probes/audit2.md), the rest here ([summary.txt](summary.txt), `part0.jsonl` to `part7.jsonl`). Two runners refitted 76,274 keys in 31.5 CPU-hours. No key failed, none is missing and each was read. Together the two parts read 444,600 ratios, 412,200 of them eligible. The rule moves 53.

| study | moved readings | label | judge inputs |
| --- | --- | --- | --- |
| evalue-limit-coverage, `rr[V=2]`, primary E3 | 15 of 1,600 draws | `experimental` | coverage uses the interval: none of the 15 changes, so it stays .953125. One rejection of 1 is lost (replicate 1486), and no gate reads it |
| same, property E3 | 28 of 4,000 draws | `experimental` | the property rows build their own normal interval from the estimate and the standard error, so nothing changes. By the reported interval replicate 2033 would lose its rejection, and no coverage changes |
| case-control-known-prevalence, property design I with one control per case | 3 of 3,600 draws, each read under two references | `supported` | upper limits only (2.870 to 3.099, 3.087 to 3.343, 3.031 to 3.178). The truth is 2.606. Coverage (.9569) and rejection (1) stay. The controls build their own interval |
| riesz-point | 4 | `experimental` | unchanged, see audit2.md |

The three `supported` readings are what the rule is for: the interval is longer on its upper side at a few skewed samples.

Five studies show a ratio without inference (ids 3, 4, 5, 19 and 23), so the rule never applies to them.

**For the builder.** Add **Recorded before** rows for evalue-limit-coverage, case-control-known-prevalence and riesz-point. With the final code refit only the 53 moved readings (a few minutes) and compare them with these files. A difference in any of them means that the code departs from the plan, or that X334 or X352 changed a static ratio.
