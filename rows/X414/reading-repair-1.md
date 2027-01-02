# X414: reading of the repaired evidence pages (step 1)
**Cleared.** 2027-01-02. Read `fd6fbc4f` of cleverly-tmle codex/x414 against [the first review](build-review-1.md) and [the repair report](repair-report-1.md). All 583 new lines on 119 pages were read. The 25 open numbers are settled, and every one stands. Four small wordings go in with step 3. Nothing else waits for them.

## What the first review asked

- Stale sentences about comparators: gone on both pages that were named. The sentences that still say "no comparator" are on pages without one.
- Sentences without a subject: each now names its study, cell or estimator. `p5` names LTMLE and SDR.
- Broken rewrites and names of the registry: none left in the new lines.
- Repetition: one pair on a page is still 89% alike (`point-treatment-survival.md`, two contrasts of two studies with their own counts). Right to keep.
- All 14 relative links in the new lines resolve. The HTML build with `-W` has not run. CI runs it on the pull request.

## The interval that the plan gives differently

The page is right. The committed row `logit_v2_a__correctly_specified` (n = 2,000, 2,000 replicates) reads SE ratio 0.9007 (0.7982 to 0.9931) and coverage 0.951 (0.9372 to 0.9626). The plan's 0.7818 to 0.9387 is in no committed table. Removing the second copy was correct.

## The 25 open numbers

| page | number | where it stands |
| --- | --- | --- |
| eight pages with a largest cluster | 2.04, 2.05, 2.06, 2.08, 2.56, 2.61, 2.76, 3.34 and 6.66 times the mean | `tests/unit/test_cluster_limits.py` draws every registered replicate again and gets these numbers. Run here: 27 passed |
| `eliminated-competing-events` | 1.32 times | `summary.csv` over the exact bound in the study: 1.324 for `risk_regimen[always @ t=2]`, the largest of eight |
| `learned-rule-intermediate` | 0.11 and 0.21 | computed from the law along the known rule: 0.114 and 0.211 |
| `mtp-pricing-censored` | retention 0.58 and above 0.20 | computed from the law: 0.587 at one node, 0.202 over three |
| `mtp-pricing`, `mtp-policy-variance` | 0.99999 | `PRIMARY_ALPHA = 1 - 1e-5` in `canonical_mtp_pricing.py`, which both studies read |
| `stacked-arm-indexed-missing-outcome-cvtmle` | 0.9995 | `canonical_mar_arm_indexed_cvtmle.py:310` |
| `hazard-multinode` | 1e-3 | `G_BOUNDS` in `canonical_hazard_multinode.py` |
| `few-cluster-point-estimands` | 1e-10 | `few_cluster_floor_tmle.py:561` |
| `two-phase-tmle` | about 0.04 | the design text in `two_phase_tmle.py:252` |
| `blip-projection` | about 1,700 units | the design note in `blip_projection.py:144` |
| `riesz-point` | 4,096 terms | `DICTIONARY_LIMIT` in `riesz/_refusals.py` |
| `continuous-modified-treatment-policies` | 320 core bins | the page's own section on the design, and `canonical_longitudinal_mtp.py` |
| `sequentially-doubly-robust-estimation` | tail size 2,326 | the page's own table |
| `projection-methods` | 0.940 to 0.946 | the page's own table: 0.9404, 0.9457, 0.9461 |
| `canonical-dr-tmle` | "120-stratum", 0.935 and 0.956 | `SCALE` in `sparse_arm_support.py` and lines 253 and 254 of its report. See wording 1 |
| `clustered-in-sample-tmle` | 111 to 149 clusters | not a measurement. See wording 2 |
| `ordinary-end-of-study-longitudinal-tmle` | 12.5 events | `_studied_widths.py:586`, a package text of the old label. See wording 3 |

## Four wordings, with step 3

1. `canonical-dr-tmle.md`: the law has 400 groups of 20 rows. 120 groups treat 90% of their rows and 280 treat 0.65%, so "120-stratum check" misleads. The treated mean's 0.935 (99% interval 0.909 to 0.955) also missed its check. Say both.
2. `clustered-in-sample-tmle.md` and `clustered-few-cluster-tmle.md`: "An outcome model holds at most 1 column per 50 clusters" and "The 3 columns also cover 111 to 149 clusters" are permissions of the registry. Say what was fitted: 3 columns on 40 to 110 equal clusters, and up to .20 columns per cluster at 100 clusters. Then say that 111 to 149 clusters and unequal sizes were not measured with 3 columns.
3. `ordinary-end-of-study-longitudinal-tmle.md`: "The studies also passed with some outcome or hazard models of more than one column per 50 rows or per 12.5 events" names no study and no model. Link the page that measured the widths, or delete it.
4. `eliminated-competing-events.md`: "One prevented cause and one remaining cause." is not a sentence. "The design had one prevented cause and one remaining cause."

The pages still say "experimental label" in older paragraphs. X413 changes those, so look for the word again after its merge.
