# X138: result of calibration attempt 4

2027-01-02. Three of the six pairs (learner, task) passed the sealed gate and can be priced. Both forests and the
linear lasso missed it on one design each and ship unpriced, as `plan-a1-rev7.md` and `plan-a1-rev6.md` declare.

## The run

Complete: 14.94 h on one Google machine (AMD EPYC 9B14, 4 whole cores), 25 windows kept, none discarded, no crash,
no restart, no trimmed or dropped cell (plans PR 3711). The machine's speed state stayed within about 1 % from window to
window. So the state correction hardly moved anything, and the slope and inverted-table controls had no power on this
run: they say nothing for or against the correction. Raw and adjusted ratios differ by at most 0.01.

## The sealed gate

The model was frozen and pushed first (`probes/p03c-frozen.json`, sha256 `13eb712f...`). The sealed file was then
opened once. A pair passes when every gated design is predicted within 1.5x of its measured CPU time.

| pair | designs | outside 1.5x | verdict | threaded price |
| --- | ---: | ---: | --- | --- |
| boosting, classification | 22 | 0 | priced | 2 threads |
| boosting, regression | 18 | 0 | priced | 2 threads |
| lasso, classification (v of 4 or more) | 18 | 0 | priced | none |
| forest, classification | 22 | 1 | unpriced | - |
| forest, regression | 18 | 1 | unpriced | - |
| lasso, regression (kappa of 1.25 or more) | 18 | 1 | unpriced | - |

The three misses are all predictions that are too high:

| pair | sealed design | measured | predicted | ratio |
| --- | --- | ---: | ---: | ---: |
| forest, classification | 18,000 rows, 60 mid columns | 14.4 s | 29.7 s | 2.06 |
| forest, regression | 18,000 rows, 60 mid columns | 89.3 s | 135.5 s | 1.52 |
| lasso, regression | 560 rows, 355 columns | 0.30 s | 0.50 s | 1.64 |

Full output: `probes/p03c-results.txt` and `.json`.

## What it means

- The rule stands: no refit with the sealed data, and no narrowing of a range after seeing them.
- The forests take most of the default library's time. On the 20,000-row binary ATE design one fit took 26.9 s
  for the forest, 5.5 s for boosting and 3.2 s for the lasso. A statement without the forest leaves out the largest part,
  so this result alone does not close X163-F10.
- Likely cause for the forests, not tested: columns with 33 to 255 distinct values are pooled with dense ones. Their cost
  stops growing with the rows once every value has been seen, which the pooled term cannot follow. The 2,500-row
  mid design passes (1.35 and 1.11), which fits that reading.
- The lasso miss lies just above the kappa limit (560 rows, 355 columns), in the range that the kappa extension added.

## Next

1. Library change with the three priced pairs: `brief-costs.md`.
2. An amended plan for the three that missed, with new sealed designs: a separate mid-column term for the
   forest, and a declared range or form for the linear lasso. It may be developed on attempt 4's `grid.jsonl` and
   on `probes/attempt4-development-designs.jsonl`: the former test designs of these three pairs, one line each with
   the measured CPU seconds and the old prediction. Read these in place of `sealed.jsonl` and `p03c-results.*`.
   They are spent: they can never test the new model, and no new test design may repeat one. Only designs that nobody
   has measured can test it. The three pairs that passed stay frozen. Attempt 4 cost about USD 6.
