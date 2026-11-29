# X94 S-b `torch-hazard-network`: pre-queue design review 1

Declaration reviewed: local branch `x94-part-b` at 150500821 in the worktree /home/user/x94-b. The
branch is not pushed. I only read the worktree. It has one untracked file,
`.pr-b-body-waivers.txt`, that is not part of the study. Commits since the declaration
(8fd9dcf2b):

- f9288dbae, the re-pilot at the retuned defaults of both learners;
- 150500821, the swap diagnosis and the conservative-SE reading.

Sources:

- guide/studies.md at plans `origin/main` 85747b62 ("Red cells" with the conservative reading;
  "Sizing");
- plan rev 2.5, sections 5 and 5.2;
- `design-review-sa.md`, `design-review-sa-2.md` and `design-review-sa-3.md`;
- the cleverly-tmle `CLAUDE.md` and `docs/development/method-benchmarking.md`.

Checks run, one worker, `CLEVERLY_REQUIRE_TORCH=1`, torch 2.15.0+cpu, `PYTHONPATH` set to the
worktree's `src`. The venv's editable install points to /home/user/x94/src, so `PYTHONPATH` must
be set.

- `pytest -n 0 tests/unit/test_torch_hazard_network_design.py`: 41 passed in 357 s.
- An independent recomputation of every pinned probability (`recompute.py`). It integrates the
  observed ratio on a grid of 20,001 points and computes Clopper-Pearson intervals directly
  from `scipy.stats.beta`. It does not use `repeated_sizing`.
- The predictive readings, integrated over the 400-draw pilot's uncertainty in the ratio, with
  and without the bootstrap correlation (`predictive.py`, `predfam.py`).
- An independent Monte Carlo of the truths. Its hazards are written from the plan's formulas,
  not from `law.hazards`, and it uses 8 × 10^6 W draws (`truths.py`).
- Refits of pilot draws 0, 45, 85 and 399 at HEAD with the initial plug-ins (`refit.py`).
- A shared-driver smoke through `tests.canonical.declared_run.run`, from an entry point kept in
  scratch (`driver_smoke.py`, `--replicates 2 --jobs 1`).
- A 32-bit enumeration of every seed stream.
- The provenance walk of `test_study_provenance._required_from` on the record.

The scripts are in /tmp/claude-0/-home-user/b5755697-08e8-5658-93d8-b000500cc36c/scratchpad/sb/.
No declared result was read.

## Verdict

**Queue after fixes, with a repeat review.**

The parts that hold:

- The law and truths are right.
- The roles are right.
- The reading code matches the guide clause for clause.
- Every pinned number reproduces.
- The diagnosis supports "no defect".
- The seed streams are disjoint.
- The pilot is the current code's.

The problems:

- **B1.** The design skips the guide's "Sizing" clause that extends a pilot whose cells read
  below 0.90 at the plug-in. Four of the six `network` cells do, and the pilot has stayed at 400
  draws. At that size the plug-in readings hide how readable the run really is. Integrated over
  the pilot's own uncertainty, the chance that no `network` cell reads "defect suspect" is
  about 0.45, not the 0.948 the declaration states.
- **B2.** The primary is sized against a bias bound taken on the wrong side. This is a sign
  error in the test. At the pilot's 80% upper bound on the bias, the primary passes with
  probability 0.85, and the shared primary rule gives 2,400 replications, not 1,200.
- **B3.** There is no runner entry point. This is the same gap as S-a review 3, B1.

B1 produces new pilot numbers and may need a decision if a departure above 1.07 is confirmed.
So a second review is needed. It can be short: it rechecks B1's numbers and the mechanical
fixes.

Counts: 3 blockers, 2 should-fix, 4 nits.

## 1. Law and truths

- **Law.** `_torch_hazard_network_law.py:109-181` matches plan 5.2 term by term:
  - the treatment, censoring and two cause logits;
  - the softmax with reference 0;
  - censoring before the event draw;
  - the wide layout with `NaN` after a unit leaves (the test checks this at `test:214-228`).
- **Truths.** Gauss-Legendre quadrature with 24 points per coordinate over (W1..W4), because W5
  enters nothing (`law:196-268`). The test pins them to 1e-12 and checks that 32 points move
  them by less than 1e-10 (`test:148-155`).
  - Witness in the test: a 2 × 10^6-unit counterfactual simulation, within 4.5 binomial SE
    (`test:175-183`).
  - My Monte Carlo, with my own hazard code and 8 × 10^6 W, puts all four risks within 1.8 MC
    SE of the pinned values: z = −1.07, −1.42, −1.67, −1.74. They are correlated through the
    shared W.
  - The plan's three-decimal truths agree to 6e-4.
- **Efficiency bounds.** `martingale_variance` (`law:225-254`) is the sum of orthogonal
  martingale terms. It is witnessed against the observed-data curve at n = 10^6, to a relative
  error of 5e-3, with a censoring-weight mutation that fails (`test:268-284`). The bounds size
  only the noise controls, and no verdict reads an efficiency ratio
  (`calibration_efficiency_ratio=False`).
- **Witnesses** (CLAUDE.md "Scientific changes"):
  - a logistic-for-softmax mutation moves the truth by more than 5e-3 (`test:186-196`);
  - a clever covariate without the censoring factor is caught by `clever_error` (`test:958-999`);
  - the oracle bases refuse another column contract (`test:287-296`).

## 2. Roles

| cells | role | gated? | why | verified |
| --- | --- | --- | --- | --- |
| `<t>__network` × 6 | positive | yes | the subject | `properties.py:336-338`, `POSITIVES` |
| `<t>__shrunken_se_control`, `<t>__noise_control` × 6 | derived controls | yes | instrument checks. Each fails the band with probability ≈ 1 at any pilot ratio | `DERIVED_CELLS`, `gates_probability` (`test:454-471`) |
| `risk1_t2`, `rd_t2`, `risk1_t4`, `rd_t4` `__main_terms` | control | yes, on coverage below 0.85 | predicted bias/SD 3.91, 4.26, 4.71, 5.02 after a 4-SE allowance (raw 4.31, 4.66, 5.11, 5.42). Pilot: 4.30, 4.50, 5.31, 5.29 | `test:368-389`. Power above 0.999 at R = 2,800, and 0.99 at exactly 2.5 SD (`test:411-421`) |
| `risk0_t2`, `risk0_t4` `__main_terms` | diagnostic | no | predicted 1.68 and 1.96 (raw 2.08 and 2.36), pilot −2.04 and −2.26. All are below 2.5, so reporting them follows the plan's control rule | `control_role` (`properties.py:270-272`). The unbiased-fit mutation turns only the gated four red (`test:1178-1196`) |
| `<t>__super_learner` × 6 | diagnostic | no | the plan's reported comparison arm S | `properties.py:349-355` |
| `<t>__oracle` × 6 | diagnostic, precondition | no | read first. A red oracle makes every `network` row and the primary unreadable | `oracle_precondition`, `red_cell_readings` (`properties.py:430-530`), `test:1199-1212` |

The main-terms gate set follows the 2.5 SD rule exactly. The two arm-0 targets fall short on
every estimate: the limit fit, the raw limit and the pilot. So reporting them is not a choice.

## 3. The reading against the guide

guide/studies.md "Red cells", `origin/main`, against `network_reading` (`properties.py:479-511`):

| guide clause | code | match |
| --- | --- | --- |
| finite-sample: 99% SE-ratio interval contains 1 | `low <= 1.0 <= high` | yes |
| finite-sample: coverage upper end ≥ 0.95, one-sided | `coverage_ci_upper >= 1 - alpha` | yes. Tested both ways (`test:871-872`) |
| finite-sample: and the diagnosis finds no defect | returns `"finite-sample candidate"`. The post-run diagnosis is named in the docstring (`:57-64`) | yes |
| conservative: interval wholly above 1, lower end ≤ 1.07 | `1.0 < low <= CONSERVATIVE_CEILING` = `margins.calibration_se_ratio[1]` | yes. The boundaries are tested: 1.07 reads conservative, 1.071 reads defect suspect (`test:874-876`) |
| conservative: exact 99% coverage lower end ≥ 0.92 | `coverage_ci_lower >= CONSERVATIVE_COVERAGE_FLOOR` = `margins.calibration_coverage[0]` | yes. The floor itself reads conservative (`test:882`) |
| conservative: published as "conservative, by up to about 10%"; shortfall row with an owner; no green row | docstring `:65-72`, `CONSERVATIVE_OWNER = "X94"` | yes |
| conservative: only when a pilot diagnosis places the departure on the conservative side with no defect | `PLUG_IN_DEPARTURES` comment `:178-203`, `test_the_diagnosis_places_the_excess_on_the_fitted_mechanisms` | yes (section 5) |
| conservative: the designed chance of each reading at R and the pilot's dispersion | `READINGS` (`test:750-757`) | yes, at the plug-in. B1 is about what the plug-in hides |
| conservative: how often R reads 1.10 as conservative | `TENTH` (`test:817-824`), "67% to 75%" | yes |
| conservative: applied to every calibration cell of the arm alike | all six `<t>__network` cells go through `network_reading` | yes |
| defect suspect: wholly above 1.07, wholly below 1, conservative under the floor | the fall-through, plus a candidate that under-covers | yes. The guide's "any other red row" covers the last case |

`calibration_verdicts` reds a positive row only on the two bands
(`calibration_efficiency_ratio=False`), so nothing else can redden a `network` row past the
reading. The oracle is read first, and a red oracle makes every row `UNREADABLE`
(`test:1199-1212`, `test:1236-1238`).

## 4. Numbers, recomputed

| quantity | pinned | recomputed (independent) |
| --- | --- | --- |
| dispersion factors (r1t2, r0t2, rdt2, r1t4, r0t4, rdt4) | 0.965, 1.021, 0.972, 1.081, 0.957, 0.953 | 0.9652, 1.0213, 0.9718, 1.0805, 0.9570, 0.9534 |
| readings at R = 2,800, pilot ratio, bias and dispersion (green / candidate / conservative / defect suspect) | r1t2 0.007/0.002/0.988/0.004; r0t2 0.217/0.077/0.706/0.000; rdt2 0.404/0.000/0.596/0.000; r1t4 0.000/0.002/0.951/0.047; r0t4 0.994/0.000/0.006/0.001; rdt4 0.984/0.000/0.016/0.000 | 0.0065/0.0015/0.9882/0.0038; 0.2171/0.0774/0.7055/0.0000; 0.4038/0.0000/0.5962/0.0000; 0.0003/0.0023/0.9505/0.0469; 0.9936/0.0000/0.0058/0.0007; 0.9843/0.0000/0.0155/0.0002 |
| true ratio 1.10 read conservative | 0.678, 0.718, 0.683, 0.754, 0.671, 0.668 | 0.678, 0.718, 0.683, 0.754, 0.671, 0.668 |
| 1.15 read defect suspect | > 0.98 | 0.987 to 0.998 |
| family at target, 2,400 / 2,800 | 0.868 / 0.954 | 0.8682 / 0.9539. The derived controls and the gates contribute 1.000 |
| family with no defect suspect at the plug-ins | 0.948 | 0.9486 |
| oracle precondition at 2,800 / 6,000 / 6,400 | 0.69 / 0.9949 / 0.9970 | 0.6907 / 0.9949 / 0.9970, so 6,400 is the smallest multiple of 400 reaching 0.995 |
| CPU, property phase | 63.27 | (22.06 + 2.31) × 2,800 + 353.28 × 400 + 2.85 × 6,400 = 227,788 s = 63.27 CPU-h, of which the Super Learner is 39.25 and the oracle 5.07 |
| CPU, primary | 7.35 | 22.06 × 1,200 / 3,600 = 7.35 |

Every pinned figure reproduces. B1 and B2 are about what these figures leave out, not about
their arithmetic.

## 5. The diagnosis

**What it shows, and it holds.**

- **Paired.** The 400 diagnosis refits reproduce the pilot's estimates and SEs
  (`test:921-924`). I refitted draws 0, 45, 85 and 399 at HEAD, and estimate and SE equal the
  committed values to all eight stored digits.
- **No defect in the variance formula.**
  - The stored clever covariates equal `1{A = a} / (g G_k)`, rebuilt from the fit's own
    mechanism, to below 1e-12 on every draw.
  - The curve rebuilt at the fit's own out-of-fold nuisances reproduces the reported SE: the mean
    per-draw gap is 0.3% to 0.65% and the median is below 0.5%.
  - On an oracle fit, where targeting barely moves the hazards, the rebuild reproduces the
    reported SE to a relative 2e-3 (`test:977-982`).
- **Where the excess sits.** The fitted nuisances raise the curve's SD by 4% to 7% over the curve
  at the truth, on every target.
  - The treatment swap closes 47% to 81% of that rise.
  - The hazard swap closes 29% to 52%, and the larger share is on `risk1_t4` alone.
  - The censoring swap closes nothing (−8% to +8%).
  - The mean inverse weight at `t = 4` rises by about 1.5%.

  That is the S-a pattern: extra spread in noisy fitted weights, not a broken formula.
- **The excess is not driven by outliers.** Per target, the median-SE ratio is within 0.01 of
  the mean-SE ratio. Dropping the five largest-SE draws moves each ratio by at most 0.015, and
  for `risk1_t4` the ratio goes up (1.084 to 1.099). The largest SE is at most 1.6 times the
  median.

**The rebuild gap is targeting, and draws 85 and 45 are explained.** The rebuilt and reported
curves differ only in their hazards: the rebuild uses the initial hazards and the reported
curve the targeted ones. The weights and clever covariates are identical. So the gap is the
targeting step by construction. The refits show what happens on the two draws:

| draw | target | initial − truth (SD) | final − truth (SD) | targeting move (SD) | rebuild gap | curve correlation |
| --- | --- | --- | --- | --- | --- | --- |
| 85 | `rd_t4` | +3.01 | +0.22 | −2.79 | 13.6% | 0.92 |
| 85 | `risk1_t4` | +3.48 | +1.90 | −1.58 | 0.4% | |
| 85 | `risk0_t4` | −1.07 | +1.23 | +2.30 | 22.4% | 0.88 |
| 45 | `risk1_t4` | +0.88 | −1.37 | −2.25 | 13.0% | 0.92 |
| 45 | `rd_t4` | +1.57 | −0.69 | −2.26 | 6.0% | 0.96 |
| 0 (typical) | `risk1_t4` | +2.63 | +0.05 | −2.59 | 0.9% | 0.99 |

- On these draws the initial hazard network starts 3 to 3.5 SD from the truth. That is where
  the "3 to 4 SD" in the brief comes from.
- The one-step path then moves the estimate by 2.2 to 2.8 SD. It converges (`converged=True`,
  214 and 340 iterations, nothing clipped) and lands within 1.9 SD of the truth.
- Moves of that size are ordinary. The pilot's mean initial bias is +1.77 SD on `risk1_t4` and
  +1.42 SD on `rd_t4`, and draw 0 moves 2.6 SD with a gap under 1%.
- What makes 85 and 45 different is that the fluctuation is uneven across units. The curve
  correlation falls to 0.88 to 0.92, so the residuals `Z_k − Q_k` change shape, not just their
  mean.
- The two draws do not carry the conservative ratio. Removing them moves the mean gap from
  0.0065 to 0.0062 on `risk1_t4`, and moves each SE ratio by at most 0.005. On the arm-1
  targets the ratio goes up without them.
- This is the targeting step working on a poor initial fit. It is not a defect.
- One more draw, 399, has the largest single gap (22.7% on `risk1_t2`, with correlation 0.988).
  It is also its largest-SE draw and is explained the same way.

**One caveat, which feeds B1.** On the arm-1 targets the curve at the truth already sits 2.4%
and 3.5% above the empirical SD. So of `risk1_t4`'s 1.084, about 1.035 comes from an empirical
SD below the efficiency bound, and only about 1.047 comes from the fitted nuisances. At 400
draws the SD itself has a relative SE of about 2.5%, the same size as the excess. On the arm-0
targets it goes the other way: the empirical SD is 3% to 6.5% above the bound, and that offsets
the nuisance rise. None of this is a defect, but it means the pilot cannot tell 1.05 from 1.10
on `risk1_t4`.

## 6. Seeds, smoke and the current code

- **`src/` is unchanged** from 3e2046010, where the pilot, the diagnosis and the smoke ran, to
  HEAD (`git diff 3e2046010 HEAD -- src/` is empty). The four refits are bitwise. The pilot and
  the smoke are therefore the current code's.
- **The defaults are those in `CONFIGURATION`.** I checked `get_params()` of both learners and
  the `LTMLE` defaults `hazard_pooling='node'`, `step_size=1e-3`, `tol=1e-10` and
  `g_bounds=(0.01, 1.0)`.
- **Seeds.** I enumerated every 32-bit value of every stream:

  | stream | values |
  | --- | --- |
  | property samples and folds | 9,200 each |
  | property learners | 8,400 |
  | primary samples and folds | 1,200 each |
  | primary learners | 3,600 |
  | pilot | 6,000 |
  | smoke | 21 |

  No two streams share a value, and no stream repeats one. The Super Learner shares the
  `network` draws and folds by design (the plan's "same draws").
- **Provenance.** The transitive walk names exactly `torch_hazard_network.py`,
  `torch_hazard_network_properties.py` and `_torch_hazard_network_law.py`. All three are in
  `STUDY.modules` (`torch_hazard_network.py:120-134`).
- **Shared-driver smoke (scratch entry point, not committed).**
  `run(torch_hazard_network, torch_hazard_network_properties, here=<scratch>)` with
  `--replicates 2 --jobs 1` behaves exactly like S-a's smoke:
  - it ran the primary through `regenerate.main` in 26 s of wall time;
  - it skipped the property phase (`properties.csv` has only its header);
  - it wrote the six artifacts and the manifest;
  - it stopped on the primary gates, as a gated record must at two replications.

  The manifest's `generated_with.subject` records Python, NumPy, SciPy, pandas, scikit-learn,
  joblib and the lock digest, but no torch version (S1).

## 7. Runner readiness

- **No entry point.** `tests/canonical/torch_hazard_network/` does not exist (B3).
- **No torch version in the manifest** (S1). S-a's fix (0e49aed29) is on the S-a branch and is
  not an ancestor of this head.
- **Branch.** `x94-part-b` is local only. The declared-run guard needs HEAD equal to a pushed
  upstream and a clean tree. Push it before writing the brief, and keep the untracked
  `.pr-b-body-waivers.txt` out of any checkout the runner uses.
- **Placement and cost.**

  | budget | CPU-h | compute on 4 cores |
  | --- | --- | --- |
  | as declared | 70.6 | about 17.7 h |
  | B2 at 2,400 and S2 at 200 | 58.3 | about 14.6 h |

  The driver has no `--shard`, so one cloud runner does it all. The declared budget is within
  the guide's 24-hour exposure limit, but the first-checkpoint "50% later" flag would land past
  24 h. The fixed budget leaves room.

## 8. The Super Learner arm (item 6)

**Recommendation: 200 draws.**

- **What the plan asks of it.** Plan 5.2 makes S a "comparison, reporting" arm: the shipped
  default beside the network, with no verdict. It tells a reader whether the network is worth
  using over the default. That is a paired comparison of bias, SD, coverage and width on the
  same draws.
- **What 400 draws cost.** 39.3 CPU-h, 62% of the property phase and 56% of the whole run, for
  rows that no gate or reading uses.
- **What 200 draws still give.** About ±0.05 on its SE ratio, ±0.015 on its coverage and ±0.07
  SD on its bias. The paired SD comparison with the network is much tighter than any of those.
  That is enough for a descriptive comparison, and it saves 19.6 CPU-h.
- **Why not drop it.** Dropping it would remove an arm the plan declares, and the comparison is
  the one users will ask about.

## Findings

### B1 (blocker): the pilot is not extended, although four gated cells read below 0.90

**Evidence:**

- guide/studies.md "Sizing" says that when the arm-pooled rule cannot size the family, you
  "size each arm at target …, extend the pilot of any arm whose plug-in pass probability is
  below 0.90, and diagnose a confirmed departure before the declaration".
- The declaration applies the first half: at-target sizing, R = 2,800 (`properties.py:141-148`).
- Four cells read below 0.90 (`PLUG_IN_DEPARTURES`, `properties.py:204-209`).
- The `network` pilot is still at 400 draws (`torch_hazard_network_pilot.py:63-65`).
- S-a extended its arm from 400 to 1,600 draws for the same trigger. S-a review 3 found the
  clause satisfied only because of that extension (section 5 there).
- Here no departure is confirmed at 99%. The two largest are `risk1_t4` (1.084 ± 0.041, 2.05
  SE) and `risk1_t2` (1.069 ± 0.037, 1.86 SE).
- The pilot's uncertainty is as wide as the reading's decision range. Its 99% upper ends are:

  | cell | 99% upper end |
  | --- | --- |
  | `risk1_t2` | 1.163 |
  | `risk0_t2` | 1.142 |
  | `rd_t2` | 1.131 |
  | `risk1_t4` | 1.191 |
  | `risk0_t4` | 1.092 |
  | `rd_t4` | 1.097 |

  At R = 2,800, `risk1_t4` reads defect suspect with probability 0.10 at a true ratio of 1.09,
  0.25 at 1.10 and 0.70 at 1.12.
- **Predictive readings** (integrated over the pilot ratio's own normal uncertainty, at the
  pilot's bias and dispersion). The "defect suspect" chance per cell is:

  | cell | defect suspect |
  | --- | --- |
  | `risk1_t2` | 0.17 |
  | `risk0_t2` | 0.08 |
  | `rd_t2` | 0.06 |
  | `risk1_t4` | 0.27 |
  | `risk0_t4` | 0.13 |
  | `rd_t4` | 0.11 |

  The arm-0 and `t = 4` difference cells get theirs from true ratios below about 0.96, on the
  anti-conservative side that keeps the full band test, as the guide intends. The family
  chance of no defect suspect is 0.45 with the pilot's bootstrap correlation (0.41 if the cells
  were independent). The declaration states 0.948 at the plug-ins (`FAMILY_READABLE`,
  `test:813`).
- For comparison, S-a's predictive defect-suspect chance was 0.003 and 0.062 per cell (S-a
  review 3, N3).
- A "defect suspect" row does not merge, so a run started now has about an even chance of
  needing a diagnosis and a rerun after spending 70 CPU-h.
- Section 5 adds that 400 draws cannot split `risk1_t4`'s excess between the empirical SD and
  the fitted nuisances.

**Fix:**

1. Extend the `network` pilot (with the main-terms arm on the same draws) from 400 to 1,600
   draws on the existing pilot streams, draws 400 to 1,599. Rerun the swap diagnosis on all
   1,600 draws. Cost:
   - `run` plus `diagnose` as they stand: about 1,200 × (21.2 + 2.4 + 21.2) s ≈ 15 CPU-h;
   - about 8 CPU-h if `diagnose` also records `initial_estimate`, `covered` and `cpu_seconds`
     and only main terms is fitted separately. `covered` can also be derived from the estimate
     and the SE.
2. Re-pin `PILOT`, `PLUG_IN`, `DISPERSION`, `READINGS`, `TENTH`, `FAMILY_READABLE`, `DIAGNOSIS`
   and `POOLED`.
3. Add the predictive figures (integrated over the pilot's uncertainty, per cell and for the
   family) beside the plug-in figures in `test_the_designed_readings_at_the_pilot_ratio` and in
   the `PLUG_IN_DEPARTURES` comment, so the declaration states readability honestly. With
   1,600 draws and unchanged means, the family figure would be about 0.78.
4. If the extension confirms a ratio whose 99% lower end is above 1.07, the conservative
   reading cannot route that cell. Diagnose it before the declaration, as the guide requires,
   and bring the decision to Eric rather than queuing.
5. If the ratios move toward 1, record that the extension was done and why no more is needed,
   as S-a's `PLUG_IN_DEPARTURES` comment does.

Keep R at the at-target 2,800. The extension buys readability, not a new R.

### B2 (blocker): the primary's bias check uses the wrong side of the pilot bound, and 1,200 is under the shared rule

**Evidence:**

- `tests/unit/test_torch_hazard_network_design.py:1075`:

  ```python
  bound = abs(bias) - float(norm.ppf(sizing.PILOT_LEVEL)) / math.sqrt(int(row["draws"]))
  ```

  This is the one-sided 80% *lower* bound, 0.061 SD. The test then asserts a pass above 0.99
  there. That adds nothing: a smaller bias always passes more easily. S-a
  (`test_torch_mlp_learners_design.py:905`) and every other design test that uses
  `PILOT_LEVEL` add the slack and test the upper bound. The docstring (`test:1064-1066`) calls it
  a lower bound, which shows the intent was the same check with the sign flipped.
- At the correct upper bound, 0.145 SD, the primary passes with probability 0.855 at 1,200
  (0.947 at 1,600, 0.983 at 2,000, 0.995 at 2,400).
- Integrated over the pilot's uncertainty in the bias (SE 0.05 SD at 400 draws), it passes with
  probability 0.896 at 1,200.
- The bias is real. The arm-1 targets sit 1.9 to 3.5 pilot SEs from zero, and `rd_t4` sits
  2.06 SE from zero (`test:631-643`).
- `primary_reading` makes a red primary a defect suspect with no finite-sample exit
  (`properties.py:533-545`). This is the class of S-a review 1, B2: "its bias gate is untested
  against the arm's finite-sample bias".
- The shared rule `repeated_sizing.primary_replicates` (clause (a): a bias of 0.15 SD passes
  with probability at least 0.90), run on this pilot (`covered = {"rd_t4": 387}`, 400 draws, one
  implementation, with or without the bias group), returns 2,400. At 1,200 its clause (a)
  reads 0.813.
- The declaration's own rule ("the smallest multiple of 400 of at least 1,000 whose at-target
  pass probability reaches 0.95", `torch_hazard_network.py:53-55`) is evaluated at zero bias.

**Fix:**

1. Flip the sign at `test:1075` to `+` and assert a pass of at least 0.99 at the upper bound.
2. Size the primary by `sizing.primary_replicates(MARGINS, {"rd_t4": covered}, draws,
   implementations=1)`, or by the corrected upper-bound check. Either gives 2,400.
3. Set `PRIMARY_REPLICATES = 2_400` and re-pin `PROJECTED_HOURS["primary"]` (14.7 CPU-h).
4. Keep `rd_t4` as the primary target. Moving the primary to an arm-0 target because its pilot
   bias is smaller would be choosing a target by its result.
5. Recheck after B1, since the bias bound tightens at 1,600 draws.

### B3 (blocker, mechanical): no runner entry point

**Evidence:**

- `tests/canonical/torch_hazard_network/` does not exist, so no `python -m
  tests.canonical.torch_hazard_network.regenerate` can start the declared run.
- `test_the_record_is_declared_and_not_registered` asserts `not record.artifacts.exists()`
  (`test:52`), so adding the directory fails that test as written. This is identical to S-a
  review 3, B1.
- The shared driver itself is sound for this study. My scratch entry point ran it (section 6).

**Fix:** mirror 0e49aed29.

1. Add `tests/canonical/torch_hazard_network/__init__.py` (empty).
2. Add `tests/canonical/torch_hazard_network/README.md`.
3. Add `tests/canonical/torch_hazard_network/regenerate.py`, calling
   `run(torch_hazard_network, torch_hazard_network_properties, here=Path(__file__).resolve().parent)`.
   Its docstring should say:
   - the resume note;
   - "needs the `torch` extra";
   - read `oracle_precondition`, then `red_cell_readings` and `primary_reading`.
4. Relax `test:52` to assert that no artifact name in `tests.canonical.regenerate.ARTIFACT_NAMES`,
   no `manifest.json` and no `run.log` exists, and that `regenerate.py` does.
5. Run the driver smoke (`--replicates 2 --output <scratch> --jobs 1`) and record it in the
   `torch_hazard_network.py` docstring.

### S1 (should-fix): the manifest does not record the PyTorch version

**Evidence:**

- `tests/studies/evidence/manifest.py:186` (`provenance`) records no torch. The smoke's
  `generated_with.subject` confirms it.
- `CONFIGURATION` (`torch_hazard_network.py:143-169`) names no version.
- The network fits are bitwise reproducible only within one PyTorch version. S-a review 3, S1
  is the same finding, fixed on the S-a branch only.

**Fix:** add the same guarded `"torch"` entry to `CONFIGURATION` as 0e49aed29 does, or bring
0e49aed29's `CONFIGURATION` helper onto this branch when it rebases on PR A. The wider fix, an
optional torch key in `provenance()`, would serve S-a, S-b and S-c at once.

### S2 (should-fix): fit the Super Learner comparison on 200 draws, not 400

**Evidence:**

- `SUPER_LEARNER_REPLICATES = 400` (`properties.py:161-163`) costs 39.3 CPU-h for reported
  rows.
- A Super Learner fit also runs inside the same payload as the gated `network` and main-terms
  fits (`properties.py:349-355`). `fit_properties` charges a failed key to every cell the key
  writes. So a Super Learner exception on draws 0 to 399 would also cost those replicates'
  gated rows and count against the failure bound of 0.01.

**Fix:**

1. Set it to 200 and re-pin `PROJECTED_HOURS["properties"]` (43.6 CPU-h). The reasons are in
   section 8.
2. Optionally say in the docstring what the arm is for: a paired descriptive comparison with
   the shipped default.
3. The failure coupling is improbable (the smoke and the 3-fit timing were clean). Leaving it
   is acceptable if the docstring states it.

### N1 (nit): two seed checks are incomplete

- `test_the_pilot_is_on_its_own_seeds_and_declared_size` (`test:500-523`) checks the pilot
  against the property samples, folds and learners and the primary samples. It does not check
  the primary folds or the primary learners.
- `test_the_smoke_reads_no_declared_seed` (`test:121-122`) compares indices, not seed values.

My enumeration finds no collision in either gap. Add both sets to `declared`, and compare the
smoke's 21 values against every declared and pilot stream, as S-a review 2, N1 asked for S-a.

### N2 (nit): the `ic_diagnostics` docstring promises a column it does not write

`torch_hazard_network_pilot.py:282-283` says each row "also holds the rebuilt one-step estimate".
`ic_diagnostics` computes none, and `DIAGNOSIS_COLUMNS` has none.

Either drop the phrase, or, when B1 reruns the diagnosis, record the initial plug-in and the
targeting move per draw. With those, section 5's table (initial error, move and gap) can be
recomputed from committed data instead of from refits.

### N3 (nit): state the 85, 45 and 399 explanation in the comment

The `PLUG_IN_DEPARTURES` comment (`properties.py:182-185`) says the targeting step "on a few
draws with a poor initial hazard fit moves the curve by up to 22%". Add one sentence:

- the initial fit starts 3 to 3.5 SD from the truth on draws 85 and 45;
- the converged one-step path moves the estimate 2.2 to 2.8 SD;
- the curve's correlation drops to 0.88 to 0.92;
- removing both draws moves no SE ratio by more than 0.005.

Also add the caveat from section 5, that part of `risk1_t4`'s excess is an empirical SD below
the bound.

### N4 (nit, plans repo): plan 5.2 still carries planning figures

`plan.md:635-639` still gives "R by the arm-pooled rule (planning figure R = 4,000)", "about
12 s per replicate for H, … about 15 s for S; about 30 CPU-h".

In rev 2.6, record:

- the at-target fallback, R = 2,800;
- the oracle count of 6,400;
- the primary size after B2;
- the Super Learner count after S2;
- the smoke cost;
- that S-b declares the conservative reading.

Section 5's common rule (`plan.md:565-566`) already allows the last point.

## Remediation order

1. B3 and S1 first. They are mechanical, and the extended pilot can then run on the final tree.
2. B1: extend the pilot and rediagnose. Re-pin the readings and add the predictive figures.
3. B2: correct the primary sizing on the extended pilot's bias.
4. S2, N1 to N4.
5. Repeat review: B1's numbers, a decision if a departure above 1.07 is confirmed, the corrected
   primary, and a design test green at the new head.

The expected budget after the fixes is about 58 CPU-h, on one cloud runner for about 15 h of
compute.
