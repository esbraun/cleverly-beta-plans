# Independent statistical review of the three fixed examples

**Keep the failed replay and both successful comparisons.** The [deposit](../runs/R-serious-witness/replay.jsonl) at `a9e12b32c42` has three ordered records, status 1 and empty stderr. It fails the [brief](../briefs/R-serious-witness.md) as a whole. I checked the printed examples against the preserved output and only the first record of each named archive. No new fits or recount. The library pin is `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

## EFA-048

The [tail archive](../runs/R-sn-main/main/tail/00000.json.gz) and replay agree on seeds 73165000 and 74165000 and counts 549, 461, 6, 984. The fit returned a table with no captured Python warning. [Line 109](../probes/R/serious_witness.py#L109) assumes equality of two different sets. [The writer](../probes/R/sn_main.py#L67) selects [four keys](../probes/R/sn_correct.py#L25). Pinned `src/cleverly/longitudinal/structural.py` lines 3604–3605 and 4355–4374 describe and export every estimate. The additional rows are the expected `ey_reference`, `ey_regimen[a]` and `ey_regimen[n]`. The brief mistook the archived subset for the entire export.

All four archived estimates, SEs and endpoints round to the following values in the saved display. Each reads supported.

| Parameter | Estimate | SE | Lower | Upper |
| --- | ---: | ---: | ---: | ---: |
| A1 intercept | 1.790030 | .279483 | 1.089410 | 2.578706 |
| A2 intercept | .553860 | .061907 | .431963 | .675368 |
| A2 interaction with A1 | .885704 | .273929 | .115903 | 1.569357 |
| Regimen contrast | 3.229594 | .077223 | 3.077727 | 3.381208 |

This reproduces the finding's printed four-place intervals and both inclusions (2 and .7). The model, learner and split qualifications in the table do not flag the six-person history. The empty readings object leaves the full-precision comparison, public issuance and inference metadata checks and all tail mutation controls unperformed. Keep `matched=false`. The discrepancy belongs to the comparator. It gives no evidence of a failed fit or changed interval.

## EFA-054 and EFA-055

Both point records agree with their archives on seeds, dimensions, treated counts, pairing keys, public numbers, support metadata and limits. Both issued supported influence-curve intervals with no captured Python warning. The exports match on the numeric fields and label. Both rejected the endpoint, label, issuance and missing-summary changes. The ridge check also rejected a planted export warning.

- [w250](../runs/E-plus-main/main/w250/00000.json.gz) has 246 treated among 500. The T01.continuous interval [.2646, .5169] misses .25. The summary warns about narrow intervals and suggests cross-fitting. The export lacks this caution. The replay did not test the suggested alternative.
- [sites26](../runs/E-plus-main/main/sites26/00000.json.gz) has 528 treated among 1,092. The T11.in_sample interval [−.0348, .1126] contains the population effect .06. Responsive sites at zero-based indices 4, 5 and 9 account for 30 + 30 + 31 patients under [the size rule](../probes/E/plus_pilot.py#L24), giving .60 × 91/1092 = .05 conditional on these sites. The summary explains few-cluster t widening. Export limits disclose measured sizes, imbalance criteria and a pending rerun. Neither flags missing rare responses.

## Disposition under protocol §2.3

Record this review as the return of the tail discrepancy to the auditor. Correct the account of the export in the audit narrative and preserve the original brief, code and failed status. No retry, replacement or retroactive pass. The published examples are reproducible at the precision claimed. Retain all three S1 findings on their existing study and recount evidence. These selected draws cannot estimate coverage, establish a mechanism or justify a new threshold. In particular EFA-048 concerns coverage among issued intervals and EFA-055 averages over random site types.
