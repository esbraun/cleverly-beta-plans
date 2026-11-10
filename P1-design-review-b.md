# P1 part (b): design review of the three EP studies

Reviewed: `ep-cate`, `ep-crr` and `ep-assessment` in the worktree `/home/user/cleverly-tmle-prb`,
branch `p1-prb` at `2c620c64`. I read the drivers, properties modules, pilots, `regenerate.py`
files and design tests. I checked them against P1-plan.md rev 2.4 (5.0, 5.2 to 5.4, the rev 2.2
note and the rev 2.4 amendment) and P1-progress-b.md, with PR-a's two design reviews as the
standard. Reviewer: design-review subagent, 2026-11-05.

The probes are in
`/tmp/claude-0/-home-user/b1a57f55-acf2-574c-a239-db51ada81161/scratchpad/prb-design-review/`.
Each script has its log beside it:

| script | what it does |
| --- | --- |
| `spy.py` | records the learners each fit calls |
| `mutate.py`, `mutate.log` | in-process mutations |
| `hessian.py`, `hessian_3000.log` | oracle Hessian check at scale |
| `slope.py`, `slope2.py` | the ep-assessment calibration slope |
| `cvtime.py` | times the ep-crr CV-size cell |
| `robust.py`, `assurance.py` | pass probabilities under pilot uncertainty |
| `smoke.py`, `smoke_*.log`, `smoke/` | end-to-end smokes |
| `hte3src/` | hte3 at `eac64673`, fetched from raw.githubusercontent |

How the probes ran:

- Every probe drew from new streams (`review_*`) of each study's record, so none touches a pilot
  or the run's streams. The smokes are the exception: they draw the run's first 2 property
  replicates, as a pre-run check is meant to.
- Every probe ran with thread variables set to 1, and they used about 2.5 CPU-hours in total.
- No source file was edited. Mutations were monkeypatches inside the probe process. The tree is
  clean at `2c620c64` (`git status` shows nothing).

## Verdicts

| study | verdict | why |
| --- | --- | --- |
| `ep-cate` | **ready to run once the red-cell readings are completed (B2)** | Laws match hte3, the learners are the declared ones, the gates and control are read by code and fail when they should. The weight mutation is caught. The growth gates' assurance is about 0.93 family-wise. |
| `ep-crr` | **fix first (B1, B2)** | No cell, and no unit test, sees the `1/g` debiasing weight on the log-ratio scale. The growth gate on `d3_simple_limited` passes with assurance of only about 0.83. Both fixes are cheap. The Hessian question is settled (no bigger run pilot needed). |
| `ep-assessment` | **ready to run** (should-fix S4 and S5 before publishing) | The calibration, control and sign claims pass with probability 1 under any reasonable pilot reading. The published `reading` column of the continuous diagnostic rows is wrong. |

Cost: 88.8 + 33.8 + 33.2 = **155.8 CPU-h** as declared. With the measured CV time (S6) it is
about 156.7 CPU-h. On 4 vCPU that is about 22.2 h, 8.7 h and 8.3 h of wall time.

## Blockers

### B1 (ep-crr). Nothing sees the propensity weight of the log-CRR debiasing

**Locations.**

- `tests/studies/ep_crr.py:194-206`: the declared misspecified learner, `DummyClassifier(prior)`.
- `:289-293`: the rescue fit.
- `tests/unit/test_ep_exact.py:398-411`: the unit witnesses.

**The CRR mutation is not caught.** `mutate.py` replaces the debiasing weight `1/(g Pi)` by the
row weight (`ep._pieces` patched in-process). It ran on `d3_complex_limited` at 4k with the
intercept learner, 6 replicates. The mutated EP reads a mean log ISE ratio of **-0.158**, against
-0.017 unmutated (per replicate: -0.24/0.08, -0.41/-0.01, 0.11/-0.02, -0.02/0.05, -0.40/-0.22,
0.01/0.01). The rescue gate (`< log 1.5 = 0.405`) passes the mutation with probability about 1.

**Why.** The log-ratio debiasing features `(1{A in pair} phi, 1{A=t} phi)` span a full per-arm
logistic model on the sieve. With an intercept-only `mu`, the unweighted debiasing is a per-arm
sieve logistic regression. The law's `logit mu0` is additive and almost in the span of the
5-cosine additive sieve, so that regression is consistent. The weight then vanishes at this law:
this is the CLAUDE.md "term that vanishes at the truth" case, and the same class as PR-a's B4
and B5. The T-learner control shows only that a debiasing step happened, not that it was the
doubly robust one.

**The CATE rescue catches the same mutation.** On `d3_complex_limited_noise2` at 4k
(3 replicates), the mutated EP reads 2.13, 2.80 and 2.87, against 0.51, 1.00 and 0.82
unmutated, with the margin at 1.099. The CATE features are differences only, so the baseline
error stays confounded.

**No unit witness covers the log-ratio weight.** `test_the_inverse_propensity_weight`
(`test_ep_exact.py:398`) runs on the difference scale only. `test_the_inverse_observation_weight`
(`:403`) covers log ratio, but it drops `1/Pi` and keeps `1/pi`. No test fails if the log-ratio
debiasing drops `1/pi`.

**Fix** (all three are cheap and change the declaration text only):

1. Add a `log_ratio` case to `test_the_inverse_propensity_weight`. Use the `indicators(law.v)`
   design and `log_crr_by_cell(law)`, as in `:408`.
2. In `ep_crr.py`'s docstring, the plan amendment and the technical reference, restate the CRR
   rescue claim. It shows that the debiasing step corrects an intercept-only `mu` at this law.
   It does not see the `1/pi` weight, which the unit test witnesses.
3. Optional, if the owner wants a study-level witness: a misspecified learner whose logit error
   lies outside the additive sieve's span. One example is a fixed offset `c W1 W2`, in the style
   of PR-a's `SlowOffset`. It needs a pilot that shows the unit-weight mutation fails the gate.
   I did not pilot it.

### B2 (ep-crr; also ep-cate). The growth gates' pass probabilities ignore pilot uncertainty, and the red-cell readings leave cases out

**The declared numbers.** `design_numbers` reports every growth gate at about 1.0. Those values
are taken at the pilot's point means. The ensemble EP's log ratio starts *below* 0 at 1k, where
EP beats a noisy oracle, and rises toward 0 at 4k. That rise is what Thm 5 predicts. The
"no growth" gate (upper bound of the change `< log 1.25`) still counts it against the margin.

**The assurance.** `assurance.py` averages `gate_pass` over the pilot's uncertainty: normal for
the mean, scaled chi-square for the SD.

| growth gate | pilot change (SE) | assurance |
| --- | --- | --- |
| ep-crr `d3_simple_limited` | 0.104 (0.070) | **0.83** |
| ep-crr `d3_complex_limited` ep | 0.040 (0.058) | 0.99 |
| ep-crr `d3_complex_limited` ep_misspecified | 0.055 (0.057) | 0.99 |
| ep-cate `d3_simple_moderate` | 0.106 (0.047) | 0.967 |
| ep-cate `d3_complex_moderate_noise2` | -0.047 (0.095) | 0.967 |
| ep-cate d20 | (8-replicate pilot) | 0.995 and 0.999 |

Family-wise, assuming independence, the assurance is **0.81 (ep-crr)** and **0.93 (ep-cate)**.
Every Thm 5, rescue and control gate stays at 1.0 under the same treatment. The pilot of 8
replicates at d = 20 and 20 at d = 3 is ample for those gates, because the margins are far away.

**The readings.** Under the declared reading, a red growth row is "a defect suspect, re-run under
a fresh declaration". That is a predictable false red with probability of about 19% for ep-crr.

**Fix** (the owner chooses; it changes the declaration before data, as in PR-a RB2):

- (a) Declare in both `regenerate.py` docstrings that a growth row red while the 1k mean log
  ratio is below 0 and the 4k Thm 5 row is green reads as EP approaching the oracle from below,
  `reporting`, not a defect suspect. Compute its probability in the design test.
- or (b) Pilot `ep-crr d3_simple_limited` at about 100 replicates per end, about 2.3 CPU-h on a
  new stream, before declaring. Then let the N2 rule choose R from 300, 450 or 600.

Do not move the margin.

**Also add these missing readings:**

- ep-cate and ep-crr: a rescue row green with its T-learner control red. The misspecification
  is then too weak for the cell to see the debiasing, so the rescue claim is withheld. The
  current text covers only "rescue red".
- ep-assessment: calibration red with the stretched control also red, which happens when the
  slope is above 1.275.

## Should-fix

**S1 (ep-crr). The Hessian bound is settled, so replace the pilot reading.** `hessian.py`
checks only the oracle: the draw, the true nuisances and the schedule's sieve design. The design
matches `fit.model.design` exactly (`checkdesign.py`). It needs no nuisance fit.

- It ran 3,000 replicates per law and n, 24,000 checks, with **0 non-positive-definite**
  Hessians. Between 24% and 33% of rows have a negative `d_t + d_r`.
- The pooled rate is below 1.25e-4 (one-sided 95%). P(all 8 groups stay within `floor(0.01R)`)
  is about 1.0000.
- The declaration's 240-check pilot gives 0.97 family-wise at the Jeffreys rate and **0.14** at
  its 95% upper rate. `hessian_failure_pass` reports per group only, and 48 of the 240 checks are
  duplicates: the `misspecified_oracle_pd` check is the same oracle on the same design.
- Commit this oracle-only pilot (minutes of CPU) and read its rate. No bigger run pilot is
  needed. Report the family-wise number, not only the per-group one (`ep_crr.py:589-597`).

**S2 (all three). A single lost replicate makes a gated row red.** The oracle and assessment
families use `unaccountable_clause`. One failed fit in any gated group reads "failures not
accountable" at any bound, and `FAILURE_BOUND = 0.01` never applies to those rows.

- The pilots had 0 failures in about 850 replicates, which only bounds the rate below about
  3.5e-3 per replicate.
- The run fits about 4,400 gated-group replicates in ep-cate alone.
- Declare beforehand how a failure-only red is read: diagnose the recorded exception, and treat
  a learner or numerical refusal as a finding about the learner. Or state the accepted risk.

**S3 (ep-cate, ep-crr). Readings published as diagnostic.**

- The `standardized_bias`, `bias_*` and coverage columns that `apply_shared_verdicts` puts on
  the `oracle_comparison` rows are meaningless, because each row is a log ratio with unit SE.
  For example, the smoke shows `standardized_bias` 498.7 on `ep_greedy_hgb`. Blank them or
  document them.
- `ep-crr`'s T-learner misspecified control has a pilot of 1.023 (SD 0.537, 24 replicates). My
  6 replicates read a mean of 0.67 (SD 0.7). Its power stays about 1, because 0.67 is still well
  above 0.405 + 0.08. The control's margin is thinner than "1.02" suggests.

**S4 (ep-assessment). The `reading` column is wrong for continuous diagnostics.**
`ep_assessment_properties.py:129-155` (`verdict`) treats every non-calibration cell as a share of
values above 0.5. The smoke's `properties.csv` therefore publishes `reading 0.0, threshold 0.80`
for `relative_sd`, `risk_difference` and `exact_difference` at both laws. Use the mean, with no
threshold, for continuous cells.

**S5 (ep-assessment). What the gated claims can detect.**

- The sign claim is near-certain at the strong law: the reported difference is -2.0 (SD 0.09).
  It fails only on a gross defect, such as a sign error in the cross term of `_risk`.
- Consider gating the accuracy instead, for example the 99% interval of `mean(reported - exact)`
  inside a fixed band. This is optional and the plan fixed the claim.
- Calibration cannot tell EP from the T-learner at this law. That is declared (it measures the
  reading), and it is fine.
- The slope's across-replicate SD is genuinely about 0.005. Three new replicates read 0.984,
  0.986, 0.989 and 0.980. A manual out-of-fold refit reproduces `_out_of_fold` exactly, so there
  is no leakage.
- The naive within-replicate sandwich SE is 0.035, because the signal and noise terms
  anticorrelate. Pass probabilities are 1.0 either way.

**S6 (ep-crr). Cost.** `CV_SECONDS = 150` is unmeasured (`ep_crr.py:600`). I measured **181 s and
183 s** per CV replicate at 1k, under 3-way contention. That adds about 0.9 CPU-h, for a total of
about 34.7. The ep-cate CV figure (200 s) matches the implementer's measured 200.4 s. The pilot
seconds of the d3 complex 1k and 2k groups include a misspecified fit that the run no longer
does, so ep-cate's 88.8 is slightly conservative. ep-cate's `cost_hours` omits its primary phase
(0.2 h), which is negligible.

## Nits

- `projection.ensemble((0.01, 0.99))` clips `pi` at 0.01, while the resolved `g_bounds` are
  0.0229 at 1k (spy). Plan 5.0 says to clip from the resolved `g_bounds`. The EP bounds `g`
  anyway, so this is harmless; say so or match.
- `hessian_rate` pools the duplicate `misspecified_oracle_pd` checks (see S1).
- The hte3 runners expect a `DRAWS.csv` and `POINTS.csv` export that no code writes. The draws
  can be regenerated from the seeded streams, so nothing extra needs saving during the run. The
  owner's comparator run needs an exporter.
- d = 20 law labels read "limited". hte3's `positivity=FALSE` is the `/1.3` propensity, and in
  the d = 20 generator `positivity=TRUE` means *better* overlap (`/5`), the reverse of d = 3.
  The code is right; a one-line docstring note would help.

## Checks that pass

**The laws match hte3 `eac64673`.** I fetched `generate_data_CATE.R`, `generate_data_CATE_HighDim.R`
and `generate_data_RR.R` at the pinned commit; they are byte-identical to the scratch copies.

- d = 3: propensities, simple and complex CATEs by overlap, baseline, noise SD 1.
- d = 20: Sigma with 0.4 off-diagonal, truncation to [-2, 2] then divided by 2, the `/1.3`
  propensity, baseline, CATEs. Rejection sampling of the truncated normal is exact.
- RR: baseline `-1 + 0.3 (sum w + sum sin 4w)`, the simple and complex log CRR, the
  propensities. The largest `mu(1, w)` is 0.79, so nothing is clipped.
- The rescue laws carry SD 2 truncated at +-8. The design test checks that the drawn noise SD
  is 2.
- `q_bounds` cover the outcome range.

**The learners are the declared ones** (`spy.py`, one fit each):

| fit | learners called |
| --- | --- |
| ep-cate ensemble | `mu`: 10 regression SuperLearner fits (`nnls`, `clip` (0, 1), 5 inner folds, 3 columns per arm), on the scaled outcome in [0, 1]. `pi`: 5 classification SuperLearner fits (`nnloglik`, `clip` (0.01, 0.99)). |
| ep-cate misspecified | 10 per-arm `LinearRegression` fits on 3 main terms, plus the ensemble `pi` |
| ep-crr ensemble | 10 classification SuperLearner fits (`clip` (0.005, 0.995)) plus `pi` |
| ep-crr misspecified | 10 per-arm `DummyClassifier(prior)` fits plus `pi` |

**Seed streams are distinct.**

- The study seeds 20261121 to 20261126 collide with no other study (grep over `tests/`).
- Run streams `property_sample` are disjoint from the pilot streams: `ise_ratio_pilot`,
  `rescue_noise_pilot`, `crr_ise_ratio_pilot`, `assessment_pilot`.
- Primary seeds use `replicate_seed` under each study's own seed, and stream seeds use the
  separate resampling seed.
- The ISE points are a fixed per-law stream shared by the pilot and the run, which is intended.
- The ensemble and misspecified fits share `random_state`, so they share the same fitted `pi`,
  as declared.

**Gates and controls are read by code.**

- `ep_cate_properties.comparison_verdicts` sets every positive, control and growth verdict from
  the declared margins.
- The control's role is "detects" (lower bound above the margin). The synthetic-row design
  tests show a non-detecting control goes red.
- The CATE rescue gate catches the unit-weight mutation, and "no debiasing" is the T-learner row
  itself (3.17 and 2.83 at 4k).
- The stretched control is the exact 1/1.5 identity: 0.6563/0.9845 on the smoke.

**Pass-probability arithmetic.** I re-derived the Thm 5 and control gates by simulating the
Student bound (`robust.py`): 1.0 at the declared R, matching `gate_pass`. The ep-assessment
calibration is 1.0 even at SD 0.035.

**Primary phase.** The obs_4k projection TMLE runs at R = 2,400 under the default `Margins()`:
SE sanity band 0.8 to 1.2, coverage floor 0.90, bias within 0.25 SD. Given PR-a's pilots, it
passes with probability about 1. Unlike PR-a, there is no 0.93 to 1.07 calibration band here.

**End-to-end smokes**, into scratch (`smoke.py`: `regenerate.main` with the primary R set to 4,
property budget 2 per group, `--jobs 3`, `--allow-failures`, `--cache` and output in scratch):

| study | exit | wall time | notes |
| --- | --- | --- | --- |
| ep-crr | 0 | 390 s | every declared cell filled, Hessian rows present, growth rows built |
| ep-assessment | 0 | 704 s | slopes 0.989 and 0.980, `relative_sd` 0.010 and 0.009 (strong), 0.060 and 0.079 (weak) |
| ep-cate | 0 | 934 s | all 20 groups, including d = 20, CV, greedy and the fixed cell |

Every run wrote its manifest and all artifacts. The gated rows read red at R = 2, as expected.
Nothing was written to the repository.

## Runner-brief corrections

1. **ep-cate wall time.** It is about 22.2 h on 4 vCPU at perfect packing, from CPU seconds the
   pilots measured under 4 jobs. Expect 22 to 25 h. Plan for a resume: the declared run keeps
   checkpoints, and a re-run with a new empty `--output` and no `--fresh` reuses them. Or use a
   16-vCPU runner (about 5.6 h). Plan 5.2's "two runs under 24 h each" no longer holds: it is one
   declared run.
2. **Order.** ep-crr (about 8.7 h) and ep-assessment (about 8.3 h) each fit one 4-vCPU day.
   Running all three in sequence takes about 39 h.
3. **ep-crr cost.** Use 34.7 CPU-h, with CV at 182 s, not 150 s.
4. **Expected reds the runner must not "fix".** Under the current declarations, the most
   likely red is an ep-crr growth row (about 17% for `d3_simple_limited`). Its reading must be
   declared (B2) before the run. Otherwise the runner must treat it as a defect suspect and stop.
5. **Thread variables.** The declared-run guard refuses unless the thread variables are 1. The
   pilots used `OMP`, `OPENBLAS` and `MKL`; set every one that `THREAD_VARIABLES` names.
6. **Smoke first.** Run the `smoke.py` pattern above (about 0.6 CPU-h for all three) on the
   runner to confirm the environment. It runs without `--replicates`-only refusals because it
   calls `regenerate.main` directly with a scratch `--output` and `--cache`.
