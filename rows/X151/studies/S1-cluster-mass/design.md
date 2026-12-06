# X151 S1: clustered intervals when cluster mass is concentrated

Declared study confirming or clearing alarm
[X150-F5](../../../../external-review/library-audit-2026-12-06/findings/X150-F5.md) (audit plan
section 2: an alarm moves no verdict until a declared study reads it). Owner: X151 (clusters and the
few-cluster floors). Pinned cleverly-tmle commit: `7fec4e78` (main). Audit confirmation study:
nothing is registered in cleverly-tmle; a fix that follows gets its own registered study.

## Question

Does the stacked (default) point TMLE report a `supported` ATE interval that under-covers when one
or a few clusters hold most of the rows, although the raw cluster count is far above the floor of
40? And is the mechanism the one the alarm suspects: the cluster-robust variance
`J * var(cluster sums) / n^2` (`inference/cluster.py:136`) losing the dominant cluster's share?

## Mechanism and prediction (written before the run)

With iid rows and a centred influence curve, a cluster of share `s_j` has
`E[S_j^2] = sigma^2 n s_j (1 - s_j)`, so `E[V_hat] / V = (1 - H) J / (J - 1)` with
`H = sum_j s_j^2`, the Herfindahl index of cluster mass, whose inverse is the Kish-type effective
cluster count `J_eff = n^2 / sum_j N_j^2`. The SE ratio is then about `sqrt((1 - H) J / (J - 1))`:
0.99 at share 0.1, 0.95 at 0.3, 0.87 at 0.5, 0.71 at 0.7, 0.44 at 0.9 (coverage about 0.61). Under
within-cluster correlation the dominant clusters' own variance is not estimable at all, so the
shortfall is at least as large. The floors read the raw count `J` (`cluster_inference_status`,
`inference/cluster.py:676`), never `H`.

## Laws

Both use the X150 probe law (`_law.py`, copied here): 6 standard normal covariates, logistic
propensity clipped to [0.08, 0.92], binary outcome with a treatment by `w3` interaction. n = 2,000.

- `iid`: rows iid; `cluster=` declares a fixed partition that carries no dependence. Truth: the
  ATE, 0.14463 by 2e6 draws (Monte Carlo SE about 2e-4, under 1% of the estimator's SD).
- `re`: a cluster random intercept `b_j ~ N(0, 0.8^2)` on the outcome logit only (independent of
  W and A, so the propensity stays correct and `b` confounds nothing). Truth: the marginal ATE
  over `b`, 0.13260 by 2e6 draws.

## Learners

Correctly specified for the target: outcome logistic regression on all pairwise interactions of
`[A, W]` (includes `A * w3`); propensity logistic regression on W (the clip at 0.08 and 0.92 binds
rarely). Neither carries a family marker, so cross-fitted fits read as the library labels adaptive
fits; the label is recorded per replicate. Under `re` the outcome regression marginal over `b` is
not exactly logistic; the propensity is correct, so the estimator stays consistent.

## Cluster designs (fixed size vectors, n = 2,000)

| design | clusters J | J_eff = 1/H | what it tests |
| --- | --- | --- | --- |
| `single` | 2,000 | 2,000 | baseline, no clustering |
| `giant<s>` | n - round(s n) + 1 | about 1/s^2 | one cluster of share s plus singletons, s in 0.1, 0.3, 0.5, 0.7, 0.9 |
| `equal201` | 201 | 201 | control: the giant0.9 count with equal sizes |
| `equal100` | 100 | 100 | control for the `re` law |
| `fewlarge` | 100 | 10.9 | realistic: 4 clusters of 15% each, 96 clusters sharing 40% |
| `tenlarge` | 110 | 36.4 | 10 clusters of 5% each, 100 clusters of 10 rows (an effective count near the 40 floor) |

## Cells (R = 1,000 each, library default `cross_fit` unless noted)

`iid_single`, `iid_giant0.1`, `iid_giant0.3`, `iid_giant0.5`, `iid_giant0.7`, `iid_giant0.9`,
`iid_equal201`, `iid_fewlarge`, `iid_giant0.9_insample` and `iid_fewlarge_insample`
(`cross_fit=False`, reported only: these read `experimental` under B2), `re_equal100`,
`re_fewlarge`, `re_giant0.5`, and reported cells for the fix design (review 1, S3): `re_giant0.3`,
`iid_tenlarge`, `re_tenlarge`. Seeds: a distinct stream per cell, `crc32(cell) * 10000 + rep`,
except that an `_insample` cell reuses its cross-fitted twin's stream so the two are paired;
`random_state=rep`.

## Measures and gates (read by `analyze.py`, fixed before the run)

Per cell: coverage of the 95% interval against the truth with its exact 99% Clopper-Pearson
interval; SE ratio `sqrt(mean(SE^2)) / SD(psi)` with a 99% bootstrap interval (2,000 resamples);
bias in Monte Carlo SE units; the share of replicates labelled `supported`; errors.

- **G0 controls valid**: `iid_single`, `iid_equal201` and `re_equal100` each have no errors, an
  upper 99% coverage bound at or above 0.93 and an upper 99% SE-ratio bound at or above 0.93. If
  any control fails, the study is inconclusive and the failure is diagnosed first.
- **G1 blocker confirmed** when G0 holds and at least one of `iid_giant0.7`, `iid_giant0.9`,
  `iid_fewlarge`, `re_fewlarge`, `re_giant0.5` is labelled `supported` in at least 95% of
  replicates and its upper 99% coverage bound is below 0.90 (the audit's alarm line). Otherwise the
  alarm is not confirmed and X150-F5 closes as a false alarm.
- **M1 mechanism (reported, not gated)**: for each `iid_giant` cell, in sample included, whether
  the prediction from the measured pieces lies in the 99% SE-ratio interval. Each replicate
  records the curve's variance on the giant's rows and on the others (the giant's nuisances are
  trained on few rows when cross-fitted, so its rows' curve is noisier: review 1, B1), and the
  prediction is `sqrt(J/(J-1) * ((1-s)^2 Ng vg + s^2 No vo + No vo) / (Ng vg + No vo))`. It informs
  the fix design, not the verdict. M1 reads primarily on `iid_giant0.9_insample`. The pieces miss a
  nuisance error shared by all giant rows (one fit on 180 rows when cross-fitted; review 2), so a
  cross-fitted miss beside an in-sample hit reads "mass mechanism plus a fold-level nuisance
  component", not a failed mechanism.
- **Fix-design readings (reported)**: each replicate also records the cluster sums' pieces and a
  leverage-adjusted SE, `sqrt(sum_j S_j^2 / (1 - N_j/n)) / n`; the table gives its coverage and
  SE ratio per cell. Under iid rows with equal curve variance on every row (in sample) it is unbiased; cross-fitted,
  the giant's rows carry about 1.45 times the variance, so its expected ratio there is about 0.85;
  under `re` it is not unbiased, which separates
  "correct the variance" from "refuse or relabel by an effective cluster count".

Designed chances (computed in design review 1). `iid_giant0.9` simulates at coverage about 0.51
to 0.575 and `iid_giant0.7` at 0.80, so G1 fires with probability about 1; `iid_fewlarge` (about
0.926) will not fire, `re_giant0.5` fires with probability about 0.1 to 0.3. A false confirmation
has probability 7e-21 per cell at true coverage 0.95 and 0.0045 at exactly 0.90. A control fails
G0 with probability 1.3e-8 at true coverage 0.95, 3.6e-3 at 0.93 and 0.075 at 0.92.

Waiver: guide/studies.md "Coverage readings" asks for 3,000 disjoint draws before narrating an
under-coverage reading. G1 reads 1,000 draws because it gates on the exact 99% upper bound below
0.90, far from the 0.92 chance readings that rule guards against; a borderline cell is narrated
only as "not confirmed". `analyze.py` prints the errored replicates of each G1 cell.

## Run

In the X151 thread (about 15 minutes on 4 cores; under the one-hour runner line):
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python s1.py <cell> 1000 $O/<cell>.jsonl`
for each cell, 4 at a time, then `python analyze.py $O`. Resumable: a rerun skips finished
replicates. Scratch: `$O=/tmp/claude-0/x151-s1` (deleted after the table is committed). Smoke: 3
replicates per cell before the run.
