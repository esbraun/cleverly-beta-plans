# X44 comparator phase: EconML 0.17.0 DynamicDML (Study queue row 43b)

Status: implemented and smoke-tested on branch `claude/project-thread-g6jdeq`. The full run has not
been started. This file is not committed.

## Route

The route is Docker, in the cloud container.

- dockerd is started by hand with `--registry-mirror https://mirror.gcr.io`, because Docker Hub
  returned HTTP 429. The base image is pulled by its pinned digest, so the mirror cannot change it.
- pip in the build failed TLS verification behind the egress proxy. The Dockerfile now takes an
  optional build secret `pip_cert`. The secret reaches pip only and enters no layer. The hashes in
  `requirements.txt` fix every installed file. A later plain `docker build` reuses the cached layer,
  so the driver's own `docker build -t image context` works without the secret.
- The parity fixture was regenerated in the container (`environment.route = container`).
- Why not a venv: the driver hashes the Dockerfile and the runner and runs the comparator through
  `Reference.run`. A venv would need a second, weaker provenance path.

## Design

### Two variants in one container run

| variant | scenarios | state of period t | nuisances | folds | output | gates |
| --- | --- | --- | --- | --- | --- | --- |
| paired | s2, s3, k, c, m | full history H_t, zero-padded | the subject's GLM design and order | the subject's 10 folds (seed 0) | `reference-results.csv` (the econml rows) | yes: truth rows and paired rows |
| markov | s2, s3, k, h, p, m | (W, S_t, A_{t-1}) | saturated GLM (order 3 binary, 4 for k) | the subject's folds | `econml-markov*.csv` extra artefacts | no: descriptive |

Excluded scenarios and the reason:

| scenario | reason |
| --- | --- |
| n | its booster draws a validation split from the row order, which the long panel changes |
| l | a blip feature reads a covariate; DynamicDML has none |
| s2w | DynamicDML's final stage takes no weights |
| s2c | DynamicDML has no cluster variance |
| h, p (paired) | a blip reads A_1, or W in phi_2 only; DynamicDML's shared X cannot state it |

### Cells (paired, `reference_scenarios`)

DynamicDML reports blip coefficients and static contrasts. It reports no counterfactual mean, so
no `ey_*` cell is paired.

| scenario | cells |
| --- | --- |
| s2 | blip A1, blip A2, ate r11 |
| s3 | blip A1, A2, A3; ate r111, ate r101 |
| k | blip A1 l1, A1 l2, A2 l1, A2 l2; ate r12, ate r21 |
| c | blip A1, A2 (dose); ate dose_mid, ate dose_high |
| m | blip A1, blip A2, ate r11 |

Framework change: `StudyRecord.reference_scenarios` declares a subset of cells the reference
reports. The schema refuses a lost or extra cell. The equivalence, the induced failures, the paired
accounting and the failure-rate claim read only the reference's declared cells.

### Expected and measured results

- Points: equal to the subject's within 6e-15 on every paired cell (probe of replicate 0 of each
  scenario, and 1,500 pilot replicates of k).
- Scalar nodes: EconML SE = subject SE x sqrt((n-1)/n) (ratio 0.99975).
- Categorical blips (k): SEs agree within 0.3%.
- Categorical contrasts (k): EconML SE / subject SE has mean 0.975 for r12 and 1.031 for r21 on
  this law. The "about 10% low" figure of the parity fixture case does not carry over; the sign
  and size depend on the law. The transposed Jacobian blocks are the cause in both cases.
- Plug-in witness: each econml row's `initial_estimate` is the same DynamicDML fit with constant
  nuisances, so `test_the_reference_moved_its_estimates_off_the_plug_in` reads a real difference.

### Markov table (declared differences)

`dynamic_dml_limit` computes the exact population limit of backward g-estimation with saturated
nuisances in the period state. Gaps (limit minus truth):

| scenario | cells with a gap | gap |
| --- | --- | --- |
| s2, k | none | 0 (Markov state suffices) |
| s3 | blip A1, A2, A3; r111, r101 | -0.050, -0.074, +0.238; +0.114, +0.187 |
| m | blip A1, A2; r11 | -0.110, +0.688; +0.578 |
| p | blip A1, A2 intercept; r11 | +0.790, +0.622; -0.088 |
| h (X = W) | A1 int, A1:W, A2 int, A2:W; r11, r10 | +0.301, -0.009, +0.221, +0.082; -0.049, +0.297 |

The history state returns every truth on s2, s3, k, c and m (unit-tested). The table reports
mean, SD, mean SE, SE ratio, coverage of the truth and of the limit, and the 99% interval of
(mean - limit)/SD with `agrees_with_limit` at +-0.25 SD. It gates nothing; failed Markov fits go
to `econml-markov-failures.csv` and its `failed` column.

### Reading rule

- Primary truth rows of econml: the standard gates (bias within 0.25 SD, coverage floor 0.90,
  SE sanity 0.8 to 1.2), under the study's `reporting` policy.
- Paired rows: the standard legs and margins (similarity +-0.15 pooled SD, RMSE ratio upper <= 1.10,
  coverage difference lower >= -0.025, calibration excess upper <= 0.05). Expected conclusions:
  "equivalent" on every cell; k r12 may read "superior" (the subject covers in all 8 discordant
  pilot pairs).
- No `accepted_reference_failure` is declared. The driver refuses that declaration when every
  reference row is valid, and the pilot predicts valid reference rows.

### Replicates

The record has one replicate count. The subject's declared count is 1,000.

The binding cell is the paired coverage leg of k r21: the reference covers in all 15 discordant
pilot pairs of 1,500, because its SE is 3% larger. Predictive rule: Jeffreys posterior of the
discordant share, beta-binomial count, one-sided 99% normal lower bound >= -0.025.

| R | P(k r21 coverage leg) |
| --- | --- |
| 1000 | 0.889 |
| 1200 | 0.925 |
| 1400 | 0.945 |
| 1600 | 0.960 |

Cell floor 0.90 and family floor 0.95 give R = 1,600 (`COMPARATOR_REPLICATES`; every other paired
leg passes with chance ~1). `tests/unit/test_structural_nested_mean_comparator.py` recomputes it
from the pinned pilot counts.

Decision for the coordinator: R = 1,600 raises the whole study's primary count from 1,000. The
alternative is to keep 1,000 and accept a 0.89 chance on that cell, which breaks the rule.

## Smoke and budget

- Smoke: registered record, 2 replicates, `--primary-only`, `--jobs 3 --reference-jobs 3`, scratch
  under `/home/claude/x44smoke`. Wall 18.7 s. Every artefact was written; 21 paired rows read
  mean differences <= 2e-15; the Markov table has 26 rows; no failures.
- 10-replicate smoke: wall 45.7 s.
- Per-replicate CPU (all scenarios): Python phase 3.8 s (n alone 2.1 s); reference 5.0 s at one core
  (53 s for 10 replicates, 3 s of it container start).

| R | Python CPU-h | reference CPU-h | total CPU-h | wall at 3 workers |
| --- | --- | --- | --- | --- |
| 1000 | 1.06 | 1.39 | 2.45 | ~0.9 h |
| 1600 | 1.70 | 2.22 | 3.92 | ~1.4 h |

The property phase is not rerun (`--skip-properties` copies the committed property artefacts).

## Full-run declaration commit (not done)

1. `STUDY = COMPARATOR_STUDY` in `tests/studies/canonical_structural_nested_mean.py`, and
   `PRIMARY_REPLICATES = COMPARATOR_REPLICATES` (if R = 1,600 is accepted).
2. Run, with `CLEVERLY_SUPPORT_RECORD` set as the study README says:
   `python tests/canonical/structural_nested_mean_study/regenerate.py --skip-properties --jobs 3 --reference-jobs 3`
3. Commit the artefacts with the flip; update the evidence page, TRACKER row 43(b) and the
   red-cell ledger as needed; run `python -m tests.prose` for doc edits.
