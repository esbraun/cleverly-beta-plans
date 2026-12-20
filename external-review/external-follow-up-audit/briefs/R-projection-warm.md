# Independent X159 projection replay for R-123 and R-124

Hold for independent preflight and coordinator release. Audit §§2.3, 2.4 and 7.
This is a new fixed-input confirmation. Keep the original
[cold pilots](../runs/R-res-early/) separate, including the completed
70-modifier interaction cell at `1dce03018d8`. No study, coverage claim,
replication probability, Monte Carlo SE, refit check on a user dataset,
exponent or attempt to exhaust memory.

## Dispatch and custody

Apply [R-res-early](R-res-early.md) in full for pins, historical sources,
worker, setup, sampling, stop conditions, polling, checkpoint custody and
recovery. Use one clean private 8-vCPU 32-GiB Linux GCP worker, one hour,
read-only library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, locked Python
3.13 dev and study extras. From the audit directory at the reviewed plans SHA
`REV` run once

```bash
bash briefs/short.sh res-early-projection-warm "$REV" projectionwarm
```

[The existing dispatcher](../probes/R/res_early.sh) already admits this
[group](../probes/R/res_early.py). Fresh interpreter per cell, 12 GiB address
limit, one job, all six recorded native thread settings one, at least 25 GiB
available to start, stop below 3 GiB. GNU time and nominal 50 ms recursive
RSS/PSS, VMS, children, threads and phase boundaries as before. Use recorded
stage exits for primary peaks. Whole-process peaks include the extra controls.
RSS sampling can miss transients and does not count independent allocations.

Poll in the foreground every few minutes throughout, including after restart.
Never end the turn mid-run. Preserve `runs/wave-res-early-projection-warm.txt`
and `runs/R-res-early/{inter30n10warm,linear70n10warm}.{jsonl,time,stderr,status}`.
Upload environment and each `re-TASK` packet immediately to private storage.
Coordinator verifies hashes and contents and commits and pushes each checkpoint.
Stop on errors, retain partials, inventory survivors, verify worker and disk
cleanup. No changed inputs or outcome-driven retries. Resume only untouched
cases after coordinator review with a fresh job suffix and fourth argument as
in R-res-early. Report raw results only.

## Frozen cells and feasibility

Reuse the two exact pilot tuples, including their harness and route blob
checks. The first is `proj-inter30-R0.json` with n reduced to 10,000. The
second uses `proj-inter70-R0.json` with the same n reduction and the historical
pilot switch to Linear. Neither primary cell sets a memory budget.

| New name | Basis | Cold pilot wall / fit / test (s) | Pilot peak RSS / VMS (GB) | Cap (s) |
| --- | --- | --- | --- | ---: |
| inter30n10warm | 30 main effects and every pair, K = 466 with intercept | 25.10 / 4.968 / 13.583 | 0.607 / 2.400 | 480 |
| linear70n10warm | 70 main effects, K = 71 with intercept | 7.60 / 1.229 / 0.279 | 0.418 / 2.288 | 240 |

Allow six and five whole cold costs respectively, including startup in every
allowance, four native fit/report pairs, a counted and a single-scan test
together, and for the first case a refusal and one admitted fit. Forecast
151 and 38 s before setup and uploads. Twice each forecast fits its cap.
Even retaining each additional allowance's entire peak RSS gives under
3.65 and 2.10 GB, doubled under 25 GiB. Pilot VMS plus the same additional
resident allowances gives under 5.45 and 3.97 GB, doubled under 12 GiB.
These are planning estimates. Release remains subject to the actual gates.
Exclude `inter70n10` (500.95 s cold, 4 × 2 × 500.95 exceeds one hour).

The observed frame is the archived point law, seed 0, p = 100, 70 AR(1)
standard normal covariates with correlation 0.5 between neighbors, 20 binary
thresholds and 10 categorical columns with 5 through 50 levels. Use exactly
`harness/data.py` at `1ca15c3b195c08bf4dbd2c10f4dee542cc291330`,
`make(family="point", n=10000, p=100, outcome="binary", seed=0, n_truth=1000)`.
No clusters or missingness. With x1 through x5 the first continuous columns,
b the first binary and c = 0.15 × ((first category code mod 5) − 2), draw
A then Y as Bernoulli with probabilities

- 0.05 + 0.90 expit(0.5 x1 − 0.5 x2 + 0.3 (x3² − 1) + 0.4 b − 0.2 + c)
- 0.05 + 0.90 expit(0.6 x1 − 0.4 x2 + 0.3 x3 x4 + 0.5 sin(x5) + 0.4 b + c + A (1 + 0.5 x1 − 0.3 b) − 0.3).

Auxiliary truth draws use a separate stream and are unused. Use
`42bd97e279ee541610e2651f2a07c89757e949d7:rows/X159/probes/routes.py`,
`ConditionalContrast` on the difference scale, first k continuous modifiers
clipped to [−6,6], point TMLE with outcome by arm and default ten folds,
seed 0. Historical adaptive L0 classifiers use logistic regression on the
first five design columns, C = 1e4, max_iter = 500. Expect 355 encoded W
columns, 356 with A, 30 planned and actual fits per estimate (ten treatment
and twenty outcome), 180,000 training rows, 30 probability calls on 30,000
rows. No calls in planning, reporting or scan controls.

## R-124 · no-refit test

One build and plan per primary cell. Run fit and full archived report four
times in the same process, releasing results between pairs. Report index 0
separately. For indices 1–3 report individual values and medians for fit
wall, learner interval union, fit minus union, test, curve, interval and
total report. Match each ordered `part` to its enclosing `reportN`.
Use monotonic `exit` elapsed for fit, cross-check against `fit.wall`. Never
add summary, curve on the 20-point x001 grid, band, prediction or formatting
to test time. Require four report entries, finite repeated Wald results
(df 465 or 70), zero post-fit learner calls and consistent learner totals.
Before controls each process should have 120 fits and 120 probability calls.

The user guide `conditional-effects.md:113` and technical reference
`conditional-effects.md:217` describe a joint test on the fitted result.
This is post-fit inference outside the diagnostics namespace. Apply §7's
no-refit cost comparison to that check explicitly, stating the scope
interpretation. Compare median test against **entire** median fit including
learners. Require a ratio above one for interactions and below one for the
linear control, inspect all paired ratios for reversals, and also compare
against fit plus build and plan as a conservative sensitivity. The two
bases differ in k and form, so this contrast alone cannot isolate cause.

After all unmodified timings use the last fit twice more. Count property
reads while forwarding every call, then reuse only its first exact tuple
within a single test. Restore the class in `finally`. Require identical
complete Wald dataclasses against the native result, one named intercept at
position zero, K + 1 reads in each variant and K + 1 versus one real scan.
`estimators/base.py:1757,1762` reads the property per coefficient even on
one split, then once for the actual test. `effect_modification.py:660–667`
scans each unnamed column against one, implying K² − 1 length-n allclose
calls (217,155 or 5,040) versus K − 1. Check that eliminating repeated
scans takes the interaction test below fit time. These two additional
timings are mechanism controls only. The dense covariance and solve in
`effect_curves.py` still require order nK² + K³ work. Do not claim a worse
overall asymptotic exponent. If controls, parity or cost separation fail,
record the discrepancy and withhold the affected inference.

## R-123 · budget prediction

Compare plan notes and the last returned fit's simultaneously live basis and
coefficient influence arrays in both cells. Require float64 contiguity,
expected shapes, nonoverlapping byte spans and no overlap with the prepared
covariates. Count only these two payloads. Expect 74,560,000 bytes versus
11,360,000. The basis is evaluated from the modifiers at
`effect_modification.py:625–631` and the separate influence matrix allocated
at `inference/influence.py:5279–5307`. No RSS baseline subtraction, learner
workspace or post-fit arrays enter this lower bound.

The point-fit guard covers this single binary treatment
(`estimators/tmle.py:5414–5463,4635–4639,5677–5684`). The width is the outcome
design, and `tmle.py:5512–5529,5557–5566` counts one target for all terms
(`7173–7196`). With five keys and one estimate the nuisance prediction is
1.35 × (8 × 9000 × 356 + 8 × 10000 × (16 + 10 + 3)) = 37,735,200 bytes for
either width. Contrast with `point-treatment-tmle.md:3546–3572`, which
counts three vectors per reported estimate and excludes learner workspace.
No second projection-specific budget check appears on this path.

After releasing the final native result, use the same interaction builder
twice more with the sole change of forwarding `max_memory_bytes`. Expect
both plans to return, 37,735,199 bytes to raise `PointMemoryError` before
any learner and 37,735,200 to admit all 30 fits. Require identical named
point estimates to the native fit and the same disjoint storage **at fit
return**, before any report. Expect 150 total fits here and 120 for Linear.
An admitted fit whose retained payload alone exceeds its prediction
demonstrates an omitted cost and inaccurate envelope. The budget compares
a prediction, not a hard allocation ceiling. Do not claim an observed OOM,
an eight-copy breach, a fit-count error or a passed memory guard for Linear.
The old [X159-F5](../../library-audit-2026-12-06/findings/X159-F5.md)
concerned basis copies and a killed 100k fit. Neither new question retries
or settles that finding.
