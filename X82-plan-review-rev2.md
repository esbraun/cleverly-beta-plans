# X82 plan review (rev 2)

**Verdict: amend then implement.** Rev 2 fixes all three rev 1 blockers and every rev 1 major in
substance. The remediation adds four new major defects. Fix N1 before Part A starts, because Part A
ships the only verdicts that need no study. Fix N2 to N4 before the short studies are declared. Under Eric's 00:26Z scope change, parts merge without their studies. M1 and M7 are superseded by the minimal checks section.

Counts: 0 blockers, 4 majors, 10 minors, 4 nits.

| severity | meaning |
| --- | --- |
| blocker | the plan cannot be implemented correctly as written |
| major | implementing as written ships a wrong claim or a wrong verdict, or wastes a study run |
| minor | a local error or gap that one sentence or one test fixes |
| nit | wording or bookkeeping |

Reviewer: Opus, adversarial statistical review, 2026-10-22. Plan: `X82-plan.md` rev 2. Code read at
cleverly-tmle `4b11f391`. The rev 2 probes in `reviews/x82/rev2/` were rerun with
`/home/user/cleverly-tmle/.venv/bin/python -I <script>` from that directory. New scripts and
outputs are in `/tmp/claude-0/x82-review2/`.

## Rev 1 findings

| id | status | evidence for the status |
| --- | --- | --- |
| B1 | fixed | The proof holds. Rerun of `b1.py`: `placebo (independent Markov): risk(always)=0.497468068021 risk(never)=0.497468068021 risk(1,0)=0.497468068021 contrast=+0.000e+00`; `mutant ...: contrast=+3.836e-01`. See the B1 note below. Minor gaps: n2, n10 |
| B2 | fixed | Rerun of `b2.py` reproduces `held: ... SE ratio 1.190; coverage 0.9782`, `plasmode: ... SE ratio 0.972; coverage 0.9457` and the prediction `1.182`. The covariate-part condition is correct for ATE, ATT, ATC and static-regimen differences (B2 note). The verdict rule on top of the exact readings is missing (N1) |
| B3 | partly | The estimator-configuration axes, the recorded `cells.csv` and the empty-registry test are right. Power is not covered per configuration (N3). Data-shape axes are missing, and the `n` extrapolation crosses a learner switch (N4). The `n` rule contradicts the check (n4) |
| M1 | fixed | Arithmetic verified. Rerun of `m7.py`: `K=81: N=5600, allowed rejections <= 331, per-cell pass 0.99897, family pass 0.9199, P(pass \| size 0.07) 5.9e-04`; `K=75: N=5500, ... family pass 0.9175`. `0.99897^81 = 0.920`. Bonferroni gives P(any rule of true size above 0.07 passes) ≤ 81 × 0.05/81 = 0.05. The power and `t`, chi-square and normal power figures in 8.3 match `m1.out`. Bookkeeping gap: n6 |
| M2 | fixed | Given the data and the seed, the refits share folds and learner state, and only the permutation varies. So the `d_r` are i.i.d. given (data, seed), and the `t_{R-1}` reference is a standard step under conditional normality. The conditional bias of a correct AIPW under permutation is O(1/n). So bias/SD is O(n^-1/2), which agrees with `m2.out` (size 0.0450 to 0.0510). The degenerate case is undefined: n7 |
| M3 | partly | Section 5.13 exists and matches `LINEAR-REMAINDER-AUDIT.md` rows 49 to 76. The claim that P11 and P12 can show the DR-TMLE term on the placebo law is wrong (n1). No verdict depends on it |
| M4 | fixed | X66 is in scope. The learned-rule null is exact. The tensor-MSM zero is correct when `psi1` holds the constant as a basis element, which the plan states. The narrowed non-tensor reading (computed null, no verdict) is sound. One ordering gap: n3 |
| M5 | fixed | CAR holds in a stronger form than stated. The generated counterfactual event process depends only on `W` and fresh noise. So it is independent of `(L̄, Ā, C̄)` and of every original exit given `W`, and each ordering of `C_t` and `A_t` identifies it. The closed-form truths are right. Nit on the node at which the exit is recoded: z1 |
| M6 | fixed | A same-seed pair shares folds, and the plan gives a witness and a mutation |
| M7 | fixed | Rerun of `m7.py` gives `total 3,251 CPU-h = 33.9 days on one 4-vCPU VM`. Thread check: one LTMLE booster fit takes `OMP=None wall 10.31 cpu 10.20` and `OMP=1 wall 10.31 cpu 10.23` (`thr.py`), so the 10.6 s figure is CPU time. Small probe gaps: n9 |
| m1 to m6, m8 to m12 | fixed | each one matches the rev 2 table and its section |
| m7 | fixed | The reason is rewritten. The new construction is defective on absorbing and end-of-study outcomes (N2) |

### B1 note: the masking question

The unmasked draw `Ā'*` is independent of the whole of `O⁻`, at-risk status included. The masked
`A'` is not independent of `O⁻`, because its `nan` pattern is a function of `O⁻`. The proof does
not need that. It needs independence on each node's at-risk set, and three facts give it:

- In cleverly the treatment is `nan` only before a censoring or past an absorbing event
  (`longitudinal/data.py:393`, `node_present` at `:2113-2126`).
- Dropout is monotone. So "at risk at `t`" is an `O⁻`-measurable event from nodes before `t`.
- On that event `A'_t = A'*_t`, which is independent of `O⁻`.

So `E[Q_{t+1} | h⁻_t, ā'_t, at risk] = E[Q_{t+1} | h⁻_t, at risk]` holds.

One property is worth stating in 5.1.2, because a reader will raise it. In the placebo panel, the
original `A_t` is an unmeasured common cause of `C_t`, `L_{t+1}` and `Y`. So censoring is not at
random given the placebo history. The exact null is unaffected, because the claim concerns the
identified g-formula functional, and every regimen of that functional equals the same functional
of `O⁻`. `b1.py` already has this structure: `C1` reads `A1`.

### B2 note: the covariate-part check

| target, generated law `f(W) + τ·A + ε` | function-of-held-data part of the influence curve | held SE ratio and coverage |
| --- | --- | --- |
| ATE | `Q1 − Q0 − ψ = 0` | exact |
| ATT | `(A/p)(Q1 − Q0 − ψ) = 0` | exact |
| static-regimen difference, `Y'` reads no `L` | node terms `H_t(Q_{t+1} − Q_t)` are 0 on the indicator set; `Q_1` terms cancel across regimens | exact |
| PAR, PAF, MTP difference | PAR: `τ(A − p) ≠ 0`. The MTP difference is 0 under linear `Q`, but it is outside the whitelist | conservative to exclude |

Write the check as a default-deny whitelist. A target with no covariate-part formula reads bias
only.

## New findings

### N1 (major). The "exact reference" generated-outcome and plasmode verdicts have no decision rule, and an exact null fails correct estimators

Evidence. Section 4.2 gives the statistic and reference of each generated-outcome and plasmode
reading: bias with its Monte Carlo SE, the SE ratio with a delta-method interval, and coverage with
a Clopper-Pearson interval. It states no rule that maps them to `passed` or `failed`. Section 4.2
still lifts them to L2 "without a family study, because their reference is exact". The exact
reference fixes the sampling law of the statistic. It does not make the natural null true. No
finite-sample TMLE has bias exactly 0, SE ratio exactly 1 or coverage exactly 0.95. A rule that
asks "does the interval contain the nominal value" therefore fails a correct estimator with a
probability that tends to 1 as `R` grows.

The plan's own B2 evidence shows it. `b2ci.py` reruns the `b2.py` plasmode arm, a correct
known-`g` AIPW with 4,000 draws, and adds the delta-method interval of the SE ratio:

```text
plasmode: SE ratio 0.9714, 95% delta interval [0.9495, 0.9938], contains 1: False
```

The plan reads this cell as the success of the fix (5.6, 8.4). An exact-null rule reads it
`failed`. At the shipped default `R = 100` the same rule passes almost anything: the SE-ratio
interval is about ±14%. So the verdict means different things at different `R`.

Remediation:

- Declare an equivalence rule per reading: `|bias| ≤ δ_b · SD`, SE ratio in `[1 − δ_s, 1 + δ_s]`,
  coverage in `[0.95 − δ_c, 0.95 + δ_c]`. Read each by "the interval lies inside the band", as the
  shipped SE-ratio rule does with `[0.93, 1.07]`.
- Size the default `R` so that a perfectly calibrated fit passes with probability at least 0.90
  (AGENT-BRIEF "Calibration cells need R sized for pass probability"). Compute this in a Part A
  design test. Below that `R`, print the readings at L1.
- Add a mutation pair. A stub with SE ratio 0.97 passes at the default `R`, and a stub with 0.85
  fails.
- Correct the sentence in 5.6 that reads 0.972 as "read correctly" to say what the band reads.

### N2 (major). The future-treatment negative-control exposure is vacuous on survival and competing panels and undefined on end-of-study panels

Evidence. Section 5.7 fits `Y_t` on `A_{t+1}`, adjusted for `(W, Ā_t)`, on the units observed at
`t`. `A_{t+1}` exists only for units still at risk at `t + 1`. Past an absorbing event the
treatment is `nan` (`node_present`, `longitudinal/data.py:2113-2126`: "`False` on a row censored
before the node or past an absorbing event"). So every unit with a recorded `A_{t+1}` has
`Y_t = 0`. The control outcome is constant, the estimate is exactly 0, and the test passes for
every law. This is the vanishing-term case of CLAUDE.md, "Scientific changes".

End-of-study panels have no `Y_t` for `t < T`. Section 6 nevertheless gives `V⁹ ¹⁰` in the columns
"LTMLE end-of-study, repeated, MSM" and "LTMLE survival, competing", and for SDR, IPSI and the
baselines.

Remediation:

- Use `Y_t` as the control outcome only when it is non-absorbing: repeated outcomes.
- Elsewhere use a time-varying covariate `L_{t+1}` as the control. It precedes `A_{t+1}` in the
  node order, and under the declared no-feedback design `A_{t+1}` does not read it.
- Refuse the construction when the declared control is constant on the analysis set.
- Add a nonzero witness: a shared unmeasured confounder of `A_{t+1}` and the control gives a
  detectable estimate.
- Correct the section 6 cells.

### N3 (major). L2 requires power on the covered configuration, but the study measures power per family group, and the containment check reads size only

Evidence. The ladder (section 1) says L2 needs "a registered study whose cells cover this fit's
configuration and measure the rule's size and power". Section 8.2 has "power cells: one per rule
and family group". About 30 power cells per part (8.6) cover 27 Part B size cells and 25 Part C
size cells. The containment check (4.1 item 7) matches each row only against "named passing
cells", which are the size cells. So the booster cells P5, P6 and L25 can license a verdict whose
power was measured only on a GLM cell.

Power moves with the learner. A flexible outcome learner can absorb a stale-row signal that a GLM
passes on to the estimate. A rule with size 0.05 and no power is a check that never fails.

Remediation (choose one):

- Add one 400-trial power cell per size-cell configuration. At about 7% of the size-cell cost, this
  adds about 230 CPU-hours at the 8.6 rates. Recompute `P` and the power `N` from the new count.
- Or define the family group as a scope axis of the power evidence. Make the containment check
  require that each covered combination has a passing power cell in its group. State the group in
  the scope sentence.

### N4 (major). The calibration scope omits the data-shape axes that move size, and the `n` extrapolation crosses a learner switch

Evidence.

- The axes in 4.1 describe the estimator, not the data. Several data axes move the size of these
  rules. Covariate dimension against `n` moves GLM overfit and separation. Binary prevalence moves
  the normality of `psi*` on the log scale. The cluster count moves the effective `n`. The arm or
  category count moves per-arm positivity. Each 8.5 cell runs on one law, for example 3 or 4
  covariates at `n = 2,000`. As written, a GLM fit with 150 covariates and a 2% outcome at
  `n = 3,000` matches the row that P2 licensed.
- For cross-fitted rows, the `n` scope has no upper bound (4.1 item 2). The booster fingerprint is
  "class name and declared hyperparameters". `HistGradientBoosting*` defaults to
  `early_stopping="auto"`, and that setting turns early stopping on above 10,000 rows (sklearn
  1.9.1, `gradient_boosting.py:534`: `self.do_early_stopping_ = n_samples > 10_000`). The
  declared hyperparameters stay the same, but above 10,000 rows the learner fits a different
  model.

Remediation:

- Add covariate count over effective `n`, minimum arm-by-outcome event count for binary outcomes,
  cluster count, and arm or category count as axes. Cover each with the calibrated value as a
  bound.
- Record resolved learner parameters, not declared ones. Or cap `n` at the largest covered value
  for learners whose behaviour switches with `n`.
- Make the scope sentence name the calibration law ("calibrated on law X at `n` = ..."), so the
  reader sees what "covered" means.

### Minor findings

| # | finding | evidence | remediation |
| --- | --- | --- | --- |
| n1 | 5.13 says P11 and P12 let the placebo see the DR-TMLE `R_3` term. On the placebo law, `g_0` is constant. A GLM or booster `g_n` fitted to a permuted `A'` has error that is mean-zero over permutations. So the linear term adds permutation variance, which the SE-free `t` absorbs, and it adds no conditional bias. Whether the original law is non-H1 is irrelevant after permutation | `LINEAR-REMAINDER-AUDIT.md:49` (the term is linear in `g_n − g_0`); 5.1.3 (the `t` reads conditional bias only) | Drop the "detecting cell" claim for the placebo. The placebo verdict does not depend on it. If a detecting cell is wanted, use a systematically offset `g` learner like the audit's `pislow` (`:112`) |
| n2 | The placebo on a known-mechanism fit tests another configuration. `refute` drops the declared known mechanism and re-estimates it (`refute.py:2187-2190`). This turns P10 (H2) into an estimated-`g` DR-TMLE, and L23 likewise. The placebo law's mechanism is known exactly: the marginal share, or `K` | code | In 5.1, pass the placebo's exact mechanism as the known mechanism, and add a witness that the refit's `fitted_method` and inference status match the original |
| n3 | Part order inversion. The A18 learned-rule cell (8.5) reads a "frozen-rule subset", which Part F builds. Part B depends on A only (section 7). The MSM placebo null (5.1.4) and the learned-rule placebo are in no part's content list | section 7 table | Move the frozen-rule replay into Part A, or make B's A18 subset reading depend on F. Assign 5.1.4 and the learned-rule placebo to Part A |
| n4 | 4.1 item 2 gives cross-fitted rows an `n` lower bound only. Item 7 requires that the row's "`n` and effective-sample-size bounds lie inside the named cells' range". An unbounded row cannot lie inside a one-point range | 4.1 | State the check: the lower bound is at least the smallest cell `n`; an upper bound exists only for in-sample rows (and for N4's switching learners) and is at most the largest cell `n` |
| n5 | Section 6 gives plasmode and held-design "SE ratio and coverage" `V` in the C-TMLE column and the g-comp and IPW columns. Shared `oat`, selector paths and F35 baselines report no interval, so SE ratio and coverage do not exist | 5.13 rows; `ctmle.py:698-732` | Add a footnote: bias only where the fit reports no interval |
| n6 | Bonferroni families change after a run. Part D adds an SNMM cell, and Part I adds AdaptiveIPTW cells "to this study" (8.5), after `N` was fixed from `K` | 8.2, 8.5 | Make each later declaration its own family, with its own `K` and `N`, and state the 0.05 bound per declaration |
| n7 | The placebo `t` is undefined when `sd_r d_r = 0`: an estimator that ignores the treatment, or one that returns the null exactly. That is 0/0, or ±∞ for a constant nonzero `d_r` | 5.1.3 | Define both cases with a named absolute floor (AGENT-BRIEF "Near-zero comparisons"). A constant nonzero `d` fails. A constant zero `d` is descriptive with the reason "the estimate does not move with the treatment". Add a witness |
| n8 | The pre-treatment control assumptions miss "the control does not affect treatment given `W`". A lagged outcome that drives treatment and is not in the adjustment set gives a nonzero target with no unmeasured confounding | 5.7 "Target" | Add the condition to the declaration that the report prints. The L3 sentence ("or an invalid control") can stay |
| n9 | Budget probe gaps. (a) The P12 probe crashed. DR-TMLE's reduced regression falls back to the outcome learner (`drtmle.py:1109`), and an `HistGradientBoostingClassifier` cannot fit a continuous target (`probe4.out`). The plan says only "not probed". (b) `TimeToEvent` costs more than the assumed 0.3 s: `TimeToEvent GLM cross-fit n=2000: median CPU 0.815 s` (`axis_time.py`), which adds about 33 CPU-hours. The learned rule costs less: `0.073 s`. (c) The "LTMLE GLM in-sample" probe passes no fold argument, and LTMLE defaults to `n_folds=10` (`longitudinal/estimator.py:4671`) | the probe outputs | Declare `reduced_outcome_learner` for P12 and include it in the fingerprint. Correct the rows in 8.6. The total stays near 3,300 CPU-hours |
| n10 | The Markov kernel has gaps. (a) Vector and mixed treatment nodes (`node_kinds` "mixed") have no kernel. (b) The continuous "rank-matched donor" is the donor itself while it is at risk, because its own dose is nearest in rank. The draw is therefore a resampled observed trajectory. (c) "Or the node is unrecorded" (5.1.2 step 3) does not occur, because a longitudinal `nan` means "not at risk" | `longitudinal/data.py:385-393`, `:2113-2126` | State (b) plainly. Define (a), or refuse it with a reason. Delete (c), or the proof needs `M` added to `O⁻` |

### Nits

| # | nit |
| --- | --- |
| z1 | 5.5.2 recodes an original event at `t_e` as censoring at `t_e`. In cleverly, the censoring row means "still under observation after time `t`" (`longitudinal/data.py:15`, `:399`). Say whether the generated `Y'_{t_e}` is drawn. Censoring from `t_e + 1` keeps one more node and stays at random |
| z2 | The family pass probability in 8.3 multiplies the per-reading probabilities, as if they were independent. Three readings in one cell share trials. Positive dependence only raises the joint pass, so the 0.90 floor holds. Say so |
| z3 | 8.3 names the session scratchpad as the script location. The scripts are committed in `reviews/x82/rev2/`. Point there |
| z4 | 8.5 counts "log RR and log OR", "PAR and PAF" and "static and dynamic regimes" as one cell each, with 3 readings. Containment matches each estimand kind separately, so `cells.csv` must hold one row per estimand. Otherwise the 81-reading count is low |

## Minimal check per verdict rule (scope change, Eric, 00:26Z)

Eric's scope change: each code part merges without waiting on its studies. A verdict stays
descriptive (L1) until its short study lands. Each study checks only what the verdict needs, and
all of them together cost tens of CPU-hours. This replaces the M1 sizing (8.3) and the M7 budget
(8.6). Under this change, N3 resolves to "one small power cell per family", and N4 resolves to
"name the calibration law in the scope sentence and cap `n` at the covered value". The fix is a
narrower scope, not more cells.

The aim of each check is to detect gross miscalibration, not to certify size to ±0.02. A size
cell with 200 trials that passes at no more than 17 rejections (8.5%) has these pass
probabilities: 0.988 at true size 0.05, 0.285 at 0.10, and 0.004 at 0.15. A power cell with 50
trials that passes at no fewer than 38 detections has these pass probabilities: 1.000 at true
power 0.95, 0.814 at 0.80, and 1.5e-4 at 0.50. The script is
`/tmp/claude-0/x82-review2/minimal.py` (exit 0). No Bonferroni correction applies. A failed cell
keeps its rule descriptive and goes to diagnosis under the red-cell rule.

| verdict rule | what must be measured to license it | smallest design that detects gross miscalibration | trials and refits |
| --- | --- | --- | --- |
| placebo `t` (5.1.3) | the size of the `t` rule on the covered family, and its power against one stale-row defect | one size cell per family (TMLE GLM, TMLE booster, C-TMLE greedy, DR-TMLE GLM, LTMLE survival GLM, SDR, IPSI, the three baselines) on the family's primary-study law. One power cell per family: a stale-row share `q` whose computed conditional shift is at least 0.85 permutation SD (power 0.95) | 200 trials × 20 refits per size cell, pass at ≤ 17 rejections; 50 trials × 20 refits per power cell, pass at ≥ 38 |
| subset `rho` (5.3) | size of the two-tailed chi-square rule; power against a halved and a doubled SE | the same trials as the placebo cell, on families with an interval (5.13). Power: source mutations at SE × 0.5 and SE × 2 (exact chi-square power 0.988 and 0.984 at `R = 20`) | 20 extra refits per size trial; 50 trials per mutation, pass at ≥ 38 |
| negative-control `z` (5.7) | the coverage of the fit's interval on a valid control law. Where the primary study already registers that family's coverage on the same law, the existing evidence covers it | one extra fit per size trial, on a declared control outcome; power: a shared unmeasured confounder at bias 3.6 SE (power 0.95) | 1 fit per trial; 50 power trials |
| generated outcome and plasmode (N1) | nothing beyond the Part A design test, because the reference is exact. The test fixes the equivalence bands and the default `R` at which a calibrated stub passes with probability ≥ 0.90 | stubs with a known SE ratio (1.00 passes, 0.85 fails) and a known bias | no study |
| future-treatment and pre-treatment controls | the point TMLE negative-control cell covers them once N2 is fixed. Each also needs a nonzero witness | fast-suite witness only | no study |
| MSM tensor placebo, learned-rule placebo | the exact null (fast-suite enumeration). The `t` size comes from the TMLE GLM cell | none beyond the family cell, with the scope sentence naming the family | no study |

Cost from the 8.6 per-fit times:

| block | CPU-hours |
| --- | --- |
| size cells, all families, three readings where 5.13 allows them | 11.6 |
| power cells, 3 rules × 7 families, 50 trials each | 3.1 |
| total | about 15 |

Breakdown of the size cells: TMLE GLM 0.2, TMLE booster placebo 5.4, C-TMLE 1.2, DR-TMLE 1.2,
LTMLE 1.2, SDR 0.9, IPSI 0.9, baselines 0.7. The LTMLE booster (cell L25, 10.6 s per fit) adds
about 12 CPU-hours at 200 trials. Leave it out, and keep booster LTMLE fits descriptive, unless a
user needs that verdict.

What the short design gives up:

- Each verdict covers only the family's calibration law, learner and `n`. The scope sentence must
  say so (N4).
- The axis cells A1 to A18 and L18 to L24 go away. On those axes the rule stays descriptive until
  someone requests a cell. The exception is a placebo whose exact null and SE-free `t` match the
  covered family's configuration on every scope axis.
- A rule whose true size is 0.08 to 0.10 passes about one time in three. State this in the
  registry's `theory` line ("checked against gross miscalibration: size ≥ 0.15 fails with
  probability above 0.99").

## Commands and outputs used

```text
$ cd reviews/x82/rev2 && python -I b1.py     # exit 0, output identical to b1.out
$ python -I b2.py                            # exit 0, output identical to b2.out
$ python -I m7.py                            # exit 0, output identical to m7.out
$ python -I /tmp/claude-0/x82-review2/b2ci.py
held: SE ratio 1.1896, 95% delta interval [1.1637, 1.2160], contains 1: False
plasmode: SE ratio 0.9714, 95% delta interval [0.9495, 0.9938], contains 1: False
$ python -I /tmp/claude-0/x82-review2/thr.py ; OMP_NUM_THREADS=1 python -I .../thr.py
OMP=None wall 10.31 cpu 10.20 / OMP=None wall 10.38 cpu 10.24
OMP=1 wall 10.31 cpu 10.23 / OMP=1 wall 10.32 cpu 10.25
$ python -I /tmp/claude-0/x82-review2/axis_time.py
learned rule CV-TMLE GLM n=2000: median CPU 0.073 s (0.10, 0.07, 0.05)
TimeToEvent GLM cross-fit n=2000: median CPU 0.815 s (0.49, 0.83, 0.81)
```

`python` is `/home/user/cleverly-tmle/.venv/bin/python` (cleverly at `4b11f391`, sklearn 1.9.1).
