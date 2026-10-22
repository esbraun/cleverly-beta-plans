# X82 plan: refutation and sensitivity checks for every estimator, with evidence-gated interpretation (rev 5)

- Row: roadmap id X82 (next free after X81, TRACKER log 2026-10-21). TRACKER row 31 (new).
- Requested by Eric, 2026-10-21 23:24Z, thread "Refutation and sensitivity checks plan"
  (cmsg_01SGEzGjUnRawkmyRzYxJfL9XYwZGgPT4NXTwsSvdHZsxK):
  > have a thread plan how to build the refutation checks for all estimators. only exclude
  > estimators if its computationally unfeasible or the calculation is unknown. especially make
  > sure sensitivity simulation results like adding a common cause, making the treatment random,
  > adding a random covariate to nuisances (see dowhy for comparators; this list may be
  > incomplete) and the evalue are available. gate interpretation assertions behind
  > theory/simulations rather than the availability of these tests themselves. [...] we are
  > committing a plan first before implementation in the library
- Repo base: cleverly-tmle main 4b11f391 (2026-10-21, after #382). Plans main e3bf151; the source
  answers `X82-sources.md` are on plans main 7ffd0d8.
- Branch: `claude/project-thread-wcd6aj` in both repos. This revision changes the plans repo only.
- Status: rev 3. Rev 1 had the Opus plan review `X82-plan-review.md` (amend then implement:
  3 blockers, 7 majors, 12 minors). Rev 2 remediated it. Rev 2 had the review
  `X82-plan-review-rev2.md` (amend then implement: 0 blockers, 4 majors, 10 minors, 4 nits).
  Rev 3 remediates every rev 2 finding and applies Eric's scale-down of 2026-10-22 00:26Z.
  Rev 4 applies Eric's refit cap of 2026-10-22 01:02Z and closes Q7 and Q8. Rev 5 raises the cap
  to 20 (Eric, 2026-10-22 01:51Z). Every question in section 12 is answered.

## Rev 5: the default refit cap is 20 (2026-10-22)

Eric, 2026-10-22 01:51Z (verbatim): "lets change to a 20 refit default cap for better coverage".

This section supersedes the cap of Rev 4. Rev 4's other changes stand.

| check | refits by default | opt-in |
| --- | --- | --- |
| `placebo` | `R = 20` (the calibrated `t` on 19 degrees of freedom) | another `n_replicates` |
| `subset` | `R = 20` | another `n_replicates` |
| `random_common_cause` | `R = 20`, each under the original fit's repeat seeds | `seed_spread=True` (20 more refits) |
| negative-control, pre-treatment and time-order controls | 1 per declared control | - |
| `dummy_outcome`, `simulated_outcome`, plasmode (400 draws) | not run | named in `tests` |
| `bootstrap_stability`, `bootstrap_measurement_error` (100 draws) | not run | named in `tests` |
| simulated common cause | not run | its own call |

**Rule.** A check runs by default only when it costs at most 20 refits of the user's fit. The
Part A test of the cap reads 20, and its mutation control is a default set that includes
`dummy_outcome` or a `random_common_cause` with a baseline refit per draw.

**Power.** At the default `R = 20` the placebo detects a 0.850 permutation SD shift, and the
subset check detects a reported SE off by a factor of 2, each with per-trial power at least 0.95
(`reviews/x82/rev4/r5_power.out`). A default report costs 60 refits of the user's fit. Rev 4 and
the code before X82 cost 15 (5 per test).

**Studies.** The short studies return to rev 3: one registry row per rule at `R = 20`, read from
the 20 draws of each trial. The `R = 5` readings and the extra `R = 5` placebo power cells of Rev 4
are dropped, so the budget is rev 3's 14.7 CPU-hours. The registry's replicate axis stays: a row
calibrated at `R = 20` covers only a report at `R = 20`, and any other `R` prints descriptive.

## Rev 4: the default refit cap (2026-10-22)

Eric, 2026-10-22 01:02Z (verbatim): "fake outcome check just should not run as a default option;
any checks that requires over 5 refits should be opt in. Q8 is no".

Where rev 3 text and this section disagree, this section holds.

**Rule.** A check runs by default only when it costs at most 5 refits of the user's fit. Every
other check runs only when the caller names it. A computed quantity that refits nothing (the
E-value, the omitted-variable bound, the tipping gamma) is not a refit check.

| check | refits | by default | change from rev 3 |
| --- | --- | --- | --- |
| `placebo` | `R`; default 5 | yes, at `R = 5` | rev 3 set the default `R` to 20. `R = 20` is now opt-in (`n_replicates=20`) |
| `subset` | `R`; default 5 | yes, at `R = 5` | as for the placebo |
| `random_common_cause` | `R`; default 5 | yes, at `R = 5` | rev 3 paired each noise refit with a same-seed baseline refit (M6), so it cost `2R`. Rev 4 refits each noise draw with the original fit's seed, so the original fit is the paired baseline and no baseline refit runs. The seed-only spread becomes opt-in (`seed_spread=True`, `R` more refits) |
| `negative_control_outcome`, pre-treatment and time-order controls | 1 per declared control | yes, when the caller declares a control | none |
| `dummy_outcome`, `simulated_outcome`, plasmode | `R`; 400 when requested | no: opt-in only | rev 3 left the generated-outcome readings at a default `R = 400` (Q7). They leave the default set. When requested, `R` defaults to 400 and a smaller `R` prints at L1 (4.2.1) |
| `bootstrap_stability`, `bootstrap_measurement_error` | `R` | no: opt-in only | none; already opt-in |
| simulated common cause (Part F) | one per strength value and draw | no: opt-in only | none; already a separate call |
| E-value, omitted-variable bound, tipping gamma, Γ bounds (Part H) | none (Part H fits its own quantile nuisances once, and refits nothing) | computed where the fit's report asks for them today | none |

`DEFAULT_TESTS` stays `("placebo", "random_common_cause", "subset")`, and
`_DEFAULT_PERTURBATION_REPLICATES` stays 5 (`refute.py:93`, `:98`). Part A adds a fast-suite test
that the default set costs at most 5 refits per check on every sweep kind. The mutation control is
a default set that includes `dummy_outcome`, or a `random_common_cause` that refits a baseline.

**Verdicts at `R = 5`.** The `t` reference of 5.1.3 and the chi-square reference of 5.3 hold at
any `R`, so the rules stay the same with `R - 1 = 4` degrees of freedom. Power falls. Command:
`/home/user/cleverly-tmle/.venv/bin/python -I reviews/x82/rev4/r5_power.py` (exit 0). Output:

```text
placebo R=5: shift for per-trial power 0.95 = 2.204 permutation SD
  subset R=5, reported SE x0.5: per-trial power 0.596
  subset R=5, reported SE x2: per-trial power 0.253
  subset R=5, reported SE x0.25: per-trial power 0.952
  subset R=5, reported SE x4: per-trial power 0.899
  subset R=5, reported SE x0.2: per-trial power 0.979
  subset R=5, reported SE x5: per-trial power 0.983
placebo R=20: shift for per-trial power 0.95 = 0.850 permutation SD
  subset R=20, reported SE x0.5: per-trial power 0.984
  subset R=20, reported SE x2: per-trial power 0.988
```

| rule | default `R = 5` detects (per-trial power 0.95 or more) | opt-in `R = 20` detects |
| --- | --- | --- |
| placebo `t` | a conditional shift of 2.204 permutation SD | 0.850 permutation SD |
| subset `rho` | a reported SE off by a factor of 5 (0.2 or 5 times) | a factor of 2 (0.5 or 2 times) |

So the default checks detect gross faults only. The report's scope sentence states the `R` and
the defect size its power cell used, and the docs name `n_replicates=20` as the stronger check.

**Studies.** Each size cell already runs 20 draws per trial. The `R = 5` reading uses the first 5
draws of the same trial, so it costs no fits. Each configuration gets one more 50-trial placebo
power cell at `R = 5`, with the stale-row share `q` sized for a 2.204 permutation SD shift. The
`R = 5` subset power reading rescales the recorded `rho` by 0.2 and 5, as 8.2 does for 0.5 and 2.
The registry gets one row per `R` value, and a fit matches a row only at that `R`. The added
placebo power cells cost about one quarter of the rev 3 placebo power cost (5 refits against 20
per trial), about 0.6 CPU-hours. The total stays about 15 CPU-hours.

**Q7 and Q8.** Q7 is closed by the rule: the generated-outcome readings leave the default set,
and `R = 400` applies only when a caller requests them. Q8 is answered no: the LTMLE booster
cell is not added, and booster LTMLE fits stay descriptive.

## Rev 3: Eric's scale-down and the rev 2 review (2026-10-22)

Eric, 2026-10-22 00:26Z (verbatim): "dont gate this work behind studies. they should be merged in
first. the study plans themselves need to be scaled down- this isnt worth thousands of hours.
design short studies that check whats necessary only".

The body is rewritten to match this table. Where rev 2 text and this table disagree, this table
holds. The rev 2 table below stays as history; its M1 and M7 rows are superseded.

| id | finding or instruction | what changed | where |
| --- | --- | --- | --- |
| Eric | no part waits on a study; studies scaled down | every code part (A, C to I) merges on its own tests and CI. Each part ships its verdict rules descriptive, as the ladder already requires. Rev 2's Part B was a study, so it becomes a follow-up. Each short study lands after its part, in its own small PR. That PR adds the registry rows, which turn the verdicts on. The studies check gross miscalibration only: 200-trial size cells and 50-trial power cells, about 15 CPU-hours in total. The Bonferroni sizing (5,600 trials), the axis cells A1 to A18 and L18 to L24, and the 3,250 CPU-hour budget are dropped. The cost is resolution: a rule of true size 0.10 passes with probability 0.28, and one of true size 0.08 with probability 0.66. The review's "about one time in three" holds at 0.10, not at 0.08. The registry `theory` line states both numbers. Q5 and Q6 are settled | 7, 8, 12 |
| N1 | the generated-outcome and plasmode readings had no decision rule, and an exact-null rule fails correct estimators | equivalence bands: `\|bias\| ≤ 0.20 SD`, SE ratio in `[0.85, 1.15]`, coverage in `[0.88, 0.99]`. Each reading passes when its 95% interval lies inside its band. The default `R` becomes 400. There a calibrated estimator passes all three with probability 0.931, a stub at SE ratio 0.97 passes with 0.899, and a stub at 0.85 passes with 0.018. Below `R = 400` the readings print at L1. The b2 plasmode reading (0.9714, interval `[0.9495, 0.9938]`) passes | 4.2, 4.3, 5.6 |
| N2 | the future-treatment control is constant on survival and competing panels, and undefined on end-of-study panels | the control is `Y_t` only on repeated-outcome panels. Elsewhere it is a time-varying covariate `L_{t+1}`. The code refuses a control that is constant on the analysis set. A nonzero witness and a constant-control mutation are added. Section 6 is corrected | 5.7, 6 |
| N3 | power was measured per family group, so a booster verdict could rest on GLM power | one power cell per size cell, with the same configuration. The containment check requires a passing size cell and a passing power cell for every covered configuration | 4.1, 8.5 |
| N4 | the scope omitted data-shape axes, and the booster changes behaviour above 10,000 rows | new scope axes: covariate count over `n`, minimum arm-by-outcome event count, cluster count, and arm count. Learner fingerprints record resolved parameters. Booster rows cap `n` at 10,000. Each scope sentence names its calibration law, `n` and learner | 4.1, 8.5 |
| n1 | the placebo cannot show the DR-TMLE linear term | the "detecting cell" claim is dropped. The placebo verdict never depended on it | 5.13 |
| n2 | the refit drops a declared known mechanism | the placebo refit receives the placebo law's exact mechanism. A witness checks that the refit's `fitted_method` and inference status equal the original's | 5.1.1, 4.3 |
| n3 | the MSM and learned-rule placebos had no part; the A18 cell needed Part F | both placebos join Part A. The A18 cell is gone, so no study reads the frozen-rule replay | 7 |
| n4 | an unbounded `n` cannot lie inside a one-point range | the `n` rule is restated per learner kind | 4.1 |
| n5 | SE ratio and coverage do not exist without an interval | footnote 15 in section 6 | 6 |
| n6 | Bonferroni families changed after a run | moot: no multiplicity correction. Each follow-up PR is its own declaration | 8.2 |
| n7 | the placebo `t` is undefined at `sd_r d_r = 0` | defined with a named floor, plus a witness | 5.1.3, 4.3 |
| n8 | the pre-treatment control may affect treatment | the declaration adds "the control does not affect treatment given `W`" | 5.7 |
| n9 | probe gaps | P12 is gone. A DR-TMLE booster is not calibrated. `TimeToEvent` (0.815 s) has no cell. The LTMLE cell declares its folds | 8.5 |
| n10 | Markov kernel gaps | the value-matched donor is stated as a resampled trajectory. Vector and mixed treatment nodes are refused with a reason. The "unrecorded node" case is deleted | 5.1.2 |
| z1 | recoded exit node | revised in C3b: the unit is censored at `t_e` (`C_{t_e} = 0`), because the container has no slot for an observed `Y'_{t_e}` without `L_{t_e+1}`, `A_{t_e+1}` | 5.5.2 |
| z2 | the family pass multiplied dependent readings | moot: no family product. The joint N1 pass is simulated, not multiplied | 4.2 |
| z3 | script location | rev 2 scripts are in `reviews/x82/rev2/`; rev 3 scripts are in `/tmp/claude-0/x82-rev3/` and go to `reviews/x82/rev3/` in this revision's commit | 8.3, 8.4 |
| z4 | one `cells.csv` row per estimand | adopted | 4.1 |

## Rev 2: review remediated (2026-10-22)

This section lists each finding and where rev 2 answers it. The body of the plan is rewritten to
match. No rev 1 text survives that this table contradicts. Rev 3 supersedes the M1 and M7 rows.

| id | finding | what changed | where |
| --- | --- | --- | --- |
| B1 | the whole-trajectory permutation is invalid on censored or survival panels | the longitudinal placebo draws a full treatment trajectory from a covariate-free first-order Markov kernel, independent of the panel, then masks it by the observed at-risk pattern. A five-line proof gives the exact null for every policy, censoring, competing risks and repeated outcomes. An exact-enumeration check gives a contrast of exactly 0; the mutation that stratifies the draw by follow-up pattern gives +0.384. Per-node permutation is rejected because it destroys persistence | 5.1.2, 4.3, 8.5 |
| B2 | the held-design generated-outcome readings of SE ratio and coverage are not exact when the target's influence curve has a covariate part | the held design reads bias only (exact for every target). It reads SE ratio and coverage only where the covariate part is identically 0 on the generated law, a condition the code checks. SE ratio and coverage elsewhere come from a plasmode with `W` resampled from its empirical law, where the truth is exact by finite enumeration. A check reproduces the defect (held-design SE ratio 1.190, coverage 0.978) and the fix (plasmode SE ratio 0.972, coverage 0.946) | 5.5, 5.6, 4.2, 4.3 |
| B3 | a family predicate licenses verdicts on fits the study did not cover | the registry row carries the calibration axes: method, axis, outcome family, treatment kind, learner fingerprints, cross-fitting and fold count, inference status, node count, and the `n` and effective sample size range. The study artifact records each cell's configuration. A fast-suite check fails when a row's scope is wider than its cells. Negative-control evidence comes from cells on a declared control law | 4.1, 4.3, 8.2 |
| M1 | null cells pass too rarely under perfect calibration; power cells are not sized | size cells use a Bonferroni-adjusted one-sided Clopper-Pearson limit, with `N` chosen so that all calibrated cells pass together with probability at least 0.90. `N` = 5,600 for Part B (81 readings) and 5,500 for Part C (75 readings). Power cells are sized from the computed power of each declared defect. Computation and output are in 8.3 | 8.2, 8.3 |
| M2 | several V cells have no theorem or standard step | the placebo verdict uses the SE-free t statistic on the permuted draws. Its `t_{R-1}` reference is a standard step given i.i.d. draws, which hold by construction. R1 found no theorem for a refitted AIPW or TMLE, so the remaining condition (conditional normality, negligible conditional bias) is measured, not proved, and the reading says so. A check gives size 0.045 to 0.051. Subset and negative control are V only where the fit's SE has validity theory | 5.1.3, 6 |
| M3 | no linear-remainder statement | new section 5.13: one row per family and reading. DR-TMLE subset, negative-control and limit readings are V only with a known mechanism (H2). The DR-TMLE placebo calibration includes a non-H1 law with an estimated index | 5.13, 8.2 |
| M4 | X66 missing; learned-rule placebo; MSM placebo | X66 joins Part F. Learned-rule contrasts join the placebo (exact null, no frozen rule needed). The MSM placebo reads an exact zero for product weights and tensor designs; elsewhere it reports the computed projection null as L1, with the reason no verdict exists | 5.1.1, 5.1.4, 7 |
| M5 | survival, competing and repeated generated outcomes undefined | held-history form: the original exit is recoded as censoring, and the generated event reads only `(W, Ā)`. That censoring is at random by construction, and the static-regimen truth is a closed form. Bias only (B2). Dynamic, MTP, stochastic and incremental targets use the plasmode | 5.5.2 |
| M6 | the shift mixes fold noise | each noise refit is paired with a same-seed baseline refit on the same folds. The report gives the paired shift and the seed-only spread. The same holds for `bootstrap_stability` | 5.2, 5.4 |
| M7 | budget underestimated | a timing probe (8.6) and the recorded 920 CPU-seconds of a default-library LTMLE fit give 3,250 CPU-hours, about 34 days of one 4-vCPU VM. Default-library calibration costs 1,960 to 60,107 CPU-hours per configuration, so it is excluded on cost (8.7) | 8.6, 8.7, Q5 |
| m1 | DiM subset witness not exact | the witness uses the HT statistic with known `g` | 4.3 |
| m2 | `f` versus `m/n` | `rho` uses `m/n` | 4.2, 5.3 |
| m3 | X46 numbers misread | dropped. The study measures fold noise directly (8.2) | 5.3 |
| m4 | DoWhy draw law | `placebo_mode="draw"` draws i.i.d. from the empirical marginal of `A`, for every treatment kind. This is a deliberate departure from DoWhy's Bernoulli(0.5) and N(0, 1), which break positivity and MTP support | 3.1, 5.1.1 |
| m5 | two DoWhy files unmapped | rows added | 3.1 |
| m6 | pre-treatment control near a function of the adjustment set | refused below a cross-fitted residual-variance floor, and refused when the control is in the primary adjustment set, with a nonzero witness | 5.7 |
| m7 | future-treatment control reason | reason rewritten. Included under a declared no-feedback design | 3.2, 5.7 |
| m8 | 5.4 and 5.12 relied on unread sources | rewritten on the R2 and R4 answers, with their read status | 5.4, 5.12 |
| m9 | ATT/ATC E-value research item | new item R7 | 9, 10 |
| m10 | Monte Carlo truth error | the bias test adds the truth's Monte Carlo variance. Point plasmodes have an exact truth | 5.6 |
| m11 | no lower size bound | the lower limit is reported. A conservative null cell does not gate; its power cell does | 8.2 |
| m12 | fold redraw in subset | the subset refit keeps the original fold labels of the drawn units | 5.3 |
| R1-R6 | source answers landed | folded into 0, 3.1, 5.1, 5.4, 5.6, 5.9 to 5.12, 9, 10. Only published and AM rows are cited as read | 0, 10 |

Rejected findings: none. One review proposal is narrowed. For the non-tensor MSM placebo the
review proposed a two-estimate comparison with a joint influence curve. Rev 2 does not adopt it as
a verdict. The permutation centre and the null estimate share data, and their joint law is not
derived (5.1.4). The null is still computed and reported.

## 0. Sources and read status

| source | what it supplies here | read status |
| --- | --- | --- |
| cleverly-tmle main 4b11f391: `src/cleverly/validation/refute.py`, `src/cleverly/assessment.py`, `src/cleverly/sensitivity/*.py` | the shipped instruments, their rules and their refusal tables | read for this plan (locators below) |
| `docs/technical-reference/validation-methods.md`, `docs/technical-reference/inference.md` | the reader-facing account of every instrument, and the inference statuses | read |
| `docs/roadmap.md` rows X9, X11 (o), X47, X48, X49, X50 (e), X51 (f), X65, X66, X67, X74, F12, F13, F15, F16, F27, F34, F35 | the existing owners of parts of this work | read |
| `LINEAR-REMAINDER-AUDIT.md` (plans repo) | the exposure of each shipped interval | read |
| `tests/unit/_capability_sweep_support.py` (`KINDS`) | one fit of each kind that the capability sweep checks | read and run: section 2.2 is its output |
| DoWhy at `2116d5cbace5a057937e03b2efba95c13140cc4c`, `dowhy/causal_refuters/*.py`, `dowhy/causal_refuter.py` | the comparator refuters and DoWhy's significance rule | read for rev 1; R6 adds the locators in 3.1 |
| `X82-sources.md` (plans main 7ffd0d8): R1 to R6 | the source answers of the research session | read. Each source row there is marked published, AM or preprint. This plan cites only published and AM rows as read. Preprint rows back plan reasoning and are never cited in docs |
| Ding and VanderWeele (2016); Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (*Rev Econ Stat*, forthcoming); Sharma and Kiciman (2020) | the shipped E-value, omitted-variable bound and simulated-confounding theory | already cited by the shipped pages. `X82-sources.md` marks the second as preprint (arXiv v6) and the third as preprint. This plan adds no new claim from either |

## 1. The ask, and the principle that answers it

Eric asks for three things.

1. Every estimator gets the refutation and sensitivity checks whose calculation is known and whose
   cost is feasible. A check is excluded only when its calculation is unknown or its cost is
   infeasible, and the exclusion says which.
2. The DoWhy family is the comparator set, and the set may be incomplete: placebo (random)
   treatment, random common cause, data subset, bootstrap, dummy outcome, add unobserved common
   cause, and the E-value.
3. An interpretation sentence or verdict ships only when theory or a simulation backs it. A
   check that runs does not, by running, license any reading of its output.

Point 3 is the design centre of this row. It needs one rule, stated once and enforced in code:

> **Evidence ladder.** Every number an instrument reports sits on one rung. A report may say only
> what its rung licenses, for the fit configuration that produced it.

| rung | name | what must exist | what the report may say |
| --- | --- | --- | --- |
| L0 | computed | the instrument runs and is tested for the right arithmetic | the numbers, with no reading |
| L1 | exact target | a derivation of the target on the perturbed law, an exact finite-support law test with a nonzero witness, and a deliberate-mutation control | "on the perturbed law the target equals T", beside the numbers |
| L2 | calibrated rule | L1; a decision rule whose reference distribution follows from a cited theorem or a standard step, or is exact on a generated law; and, unless the reference is exact, a registered study whose cells cover this fit's configuration and measure the rule's size and power | a verdict (`passed` / `failed`) and its scope sentence |
| L3 | design reading | L2, plus the declared assumptions under which a failure points to a named cause, such as a valid negative control | the named cause, conditional on the declared assumptions |

"Covers this fit's configuration" is defined in 4.1 (B3). The
[Theory and comparators](https://github.com/esbraun/cleverly-tmle/blob/main/docs/architecture-invariants.md#theory-and-comparators)
invariant still holds. A comparator corroborates a construction and never replaces a derivation or
a calibration study.

## 2. What exists today

### 2.1 Estimator families

| family | methods | result family | refit replay |
| --- | --- | --- | --- |
| point TMLE | `TMLE` on arm means, ATE, RR, OR, ATT, ATC, multi-arm, PAR, PAF, natural course, regimes, known stochastic regimes, learned rules, MTP shifts (scalar and vector), incremental (binary and categorical), point MSM, CDE, missing outcomes, missing treatment, known mechanism, clusters, strata, weights, CV-TMLE, repeats, point-treatment survival (`TimeToEvent`) | `point` | yes |
| collaborative TMLE | `CTMLE` greedy, ordered, discrete, lasso, learners, `oat`, per-arm `oat`, `derivative` (C-TMLE0) | `point` | yes |
| DR-TMLE | `DRTMLE` with every guard, MAR, composite, multi-arm | `point` | yes |
| longitudinal TMLE | `LTMLE` static, dynamic, stochastic and MTP regimens; survival and competing risks; repeated outcomes; longitudinal MSM; clusters; cross-fitting; repeats; known node mechanisms; hazard and isotonic survival models | `longitudinal` | yes |
| SDR | `SDR` (sequentially doubly robust), including repeated outcomes | `longitudinal` | yes |
| IPSI | `IPSI` (Kennedy incremental over time), including repeated outcomes | `longitudinal` | yes |
| sequential baselines | `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` | `longitudinal` | yes |
| structural nested mean | `StructuralNestedMean` (`snmm`), influence-curve intervals | `structural` (Part D) | yes |
| adaptive-propensity IPTW | `AdaptiveIPTW` | not on main (X21 in progress, thread alognj) | - |

`variable_importance` is an assessment that refits, not an estimator. It is out of scope.

### 2.2 Instrument coverage on main 4b11f391

The table is the output of the capability rows on the sweep's fits
(`tests/unit/_capability_sweep_support.py:KINDS`, run 2026-10-21 by this thread; script
`reviews/x82/matrix.py`, output `reviews/x82/matrix.json`). `run` means the row reads `passed`, so
the operation runs. Other cells give the status and the owning roadmap row. The sweep builds its
fits with the estimators directly, so `simulated_confounding` reads `unavailable` (no
identification metadata) on every sweep fit. Section 2.3 gives its coverage on study-built fits.
The four `reconfigured_*` kinds refuse refits (`assessment.py:1302-1305`) and are not listed.

| fit kind | refute | truncation | E-value | omitted-variable bound and contour | benchmark | missingness tilt |
| --- | --- | --- | --- | --- | --- | --- |
| TMLE ATE, binary, multi-arm, weighted, stratified, clustered | run | run | run | run | run | n/a |
| TMLE missing outcome | run | run | unavailable (Gaussian with a response mechanism) | unavailable X9 | unavailable X9 | run |
| TMLE shift | run | run | n/a | unavailable X9 | unavailable X9 | n/a |
| TMLE CDE | run | run | unavailable X49 | unavailable X9 | unavailable X9 | n/a |
| TMLE MSM, regime, policy means | run | run | n/a | unavailable X9 | unavailable X9 | n/a |
| TMLE incremental | run | unavailable (g is in the estimand) | n/a | refused (`ipsi` axis) | refused | n/a |
| TMLE learned rule | unavailable X11 | run | unavailable F27 | unavailable X11 | unavailable X11 | unavailable F27 |
| TMLE natural course | run | run | n/a | unavailable X9 | unavailable X9 | unavailable X65 |
| TMLE missing treatment | run | run | run | unavailable X9 | unavailable X9 | n/a |
| C-TMLE (`oat`, ordered) | run | run | unavailable F19 (`oat`: no interval) | unavailable X51 | unavailable X51 | run with missing outcomes |
| DR-TMLE (all fitted kinds) | run | run | unavailable X65 (c) | unavailable X50 | unavailable X50 | run with missing outcomes |
| LTMLE (all four kinds) | unavailable X67 | run | unavailable F16 | unavailable F16 | unavailable F16 | unavailable F16 |
| IPSI | unavailable X67 | run | unavailable F16 | unavailable F16 | unavailable F16 | unavailable F16 |
| g-computation, parametric g-formula | unavailable X67 | unavailable (no mechanism) | unavailable F16 | unavailable F16 | unavailable F16 | unavailable F16 |
| sequential IPW | unavailable X67 | run | unavailable F16 | unavailable F16 | unavailable F16 | unavailable F16 |
| SDR | not in the sweep; the SDR branch of `assessment_capabilities` (`assessment.py:593-602`) declares as LTMLE | | | | | |
| SNMM | the `structural` family (Part D): every sensitivity row refuses (F16, F13, or not applicable) | | | | | |

`refute` runs these tests where it runs: `placebo`, `random_common_cause`, `subset`,
`negative_control_outcome`, `dummy_outcome`, `simulated_outcome`, `bootstrap_measurement_error`.
The generated-outcome tests cover a Gaussian outcome and an additive `ate`, `att` or `atc` only.

### 2.3 Simulated confounding on study-built fits

From `validation-methods.md`, "Simulated common-cause stress surface": ordinary TMLE covers
conditional binary arm means, ATE, ratios, PAR, PAF, ATT, ATC, regimes, incremental means and
contrasts, MSM coefficients and modified-policy means. Binary C-TMLE and DR-TMLE cover arm means,
ATE and ratios. X47 holds seven refused point compositions (multi-arm, clustered, categorical
benchmark, estimated weights, missing outcome or treatment, intermediate, `q_bounds`). X48 and F13
hold every longitudinal fit. X66 holds the further compositions (5.8).

### 2.4 Which shipped outputs assert an interpretation, and on what evidence

| output | rule (`refute.py` line on 4b11f391) | what backs the reading today | rung today |
| --- | --- | --- | --- |
| `placebo` `passed` | mean of 5 permuted refits within `max(3 SE / sqrt(R), 1.5 SE)` of the null (`refute.py:2166-2172`) | the null value is exact (L1). The tolerance is a heuristic with no stated size and no study | L1, but publishes a verdict |
| `random_common_cause` `passed` | mean shift of 5 refits within 3 SE (`:2204`) | the target is unchanged (L1). No size, no power. The refits use a fresh seed, so the shift includes fold noise | L1, publishes a verdict |
| `subset` `passed` | SD of 5 subsample estimates at most `3 * SE * sqrt(1/f)` (`:2224-2232`) | **defective reference**: the scatter has SD of about `SE * sqrt(1/f - 1)` (5.3). At `f = 0.7` the rule expects 1.20 SE where the right value is 0.65 SE. The review's check shows a rejection rate of 0.0000 against a halved SE over 2,000 data sets | L0, publishes a verdict |
| `negative_control_outcome` `passed` | the control estimate within 3 control SE of the null (`:2268`) | the null holds under negative-control assumptions the code does not record | L1, publishes a verdict |
| `dummy_outcome`, `simulated_outcome` `passed` | `EmpiricalInclusionRule`: the declared effect inside the central 95% of 100 refits | exact target (L1). The rule fails only when at most two draws fall on one side (probability about `8e-27` under the null), so it has almost no power against bias | L1, publishes a verdict |
| `bootstrap_measurement_error` `passed` | the same rule against the original estimate | the target changes under measurement error, so "includes the original" is a description | L0, publishes a verdict |
| combined report row `refute` | `FAILED` if any test failed, else `PASSED` (`assessment.py:3394-3401`) | inherits the above | - |
| E-value point and limit | Ding and VanderWeele (2016) bounding factor | theorem for the point; the limit inherits the interval's coverage evidence | L2 for the exact branch on a family with registered coverage, L1 elsewhere |
| omitted-variable bound and robustness value | Chernozhukov et al. Theorem 2 and Equation (14); limit SE study `omitted-variable-bound` | theorem plus a registered coverage study (TMLE, linear law) | L2 for that scope |
| simulated confounding | no verdict; `movement_scale` descriptive | - | L0 by design, correctly labelled |
| missingness tilt, tipping gamma | identification under the logit tilt | theorem; the tipping limit inherits the interval | L1 / L2 as the E-value |

Five refute rules publish a verdict without L2 evidence, and `subset` compares against the wrong
reference. The sensitivity analyses label their readings correctly, so the gate changes their
wording only where a limit is read on a configuration without coverage evidence.

## 3. The comparator set

### 3.1 DoWhy at 2116d5c, mapped

| DoWhy refuter or analyzer | file | cleverly instrument | this row |
| --- | --- | --- | --- |
| placebo treatment, `placebo_type="permute"` | `placebo_treatment_refuter.py` | `refute(tests=("placebo",))` | rule replaced (5.1); longitudinal and SNMM adapters (Part C, D) |
| placebo treatment, random draw (default `"Random Data"`) | same, `:100-145`: Bernoulli(0.5), uniform categories, or N(0, 1) for floats | none | added as `placebo_mode="draw"`: i.i.d. draws from the empirical marginal of the treatment. Deliberate departure: DoWhy's laws change the arm shares and give a continuous dose unbounded support, which breaks positivity and MTP support. The null is the same as for the permutation (5.1) |
| random common cause | `random_common_cause.py` | `random_common_cause` | descriptive, paired-seed shift (5.2); per-node noise covariates for longitudinal fits |
| data subset (`subset_fraction=0.8`) | `data_subset_refuter.py` | `subset` (default 0.7) | reference fixed, rule replaced, folds kept (5.3) |
| bootstrap, with optional `noise` | `bootstrap_refuter.py` | `bootstrap_measurement_error` (noise), none without noise | split into `bootstrap_stability` (no noise) and the measurement-error sensitivity, both descriptive (5.4). R6 reads two possible defects at `:113` and `:129`. Comparator parity is for the resampling law only |
| dummy outcome | `dummy_outcome_refuter.py` | `dummy_outcome`, `simulated_outcome` | readings replaced (5.5); plasmode added (5.6) |
| add unobserved common cause, `"direct-simulation"` | `add_unobserved_common_cause.py` | `simulated_confounding` | X47, X48, X66 (Part F) |
| same, `"linear-partial-R2"` | `linear_sensitivity_analyzer.py` | none | not applicable: it bounds an OLS coefficient, and cleverly ships no OLS estimator. The nonparametric bound generalizes it |
| same, `"non-parametric-partial-R2"`, `reisz.py` | `non_parametric_sensitivity_analyzer.py` | omitted-variable bound, robustness value, benchmark, contour | X9, X50 (e), X51 (f) coverage (Part G) |
| partially linear sensitivity analyzer | `partial_linear_sensitivity_analyzer.py` | none | not applicable: cleverly ships no partially linear estimator. The nonparametric bound covers the same targets |
| same, `"e-value"` | `evalue_sensitivity_analyzer.py` | `evalue` | X49, X65, survival point (Part G) |
| graph refuter | `graph_refuter.py` | none | excluded by Eric's Q3 decision: it tests a user DAG, not an estimate, and cleverly holds no graph object |
| OverRule overlap rules | `assess_overlap_overrule.py`, `overrule/` | the support report describes overlap | after beta (Q3) |
| overlap assessment | `assess_overlap.py` | the support report | after beta, with OverRule (Q3) |
| `test_significance` | `causal_refuter.py:182`; null "the estimate is a part of the distribution" (`:203-204`); fewer than 100 draws use a one-sided normal p-value that is not doubled (`:155-179`) | none | not adopted. For subset, bootstrap and random common cause the original estimate sits at the centre of the draws by construction (R6: `random_common_cause.py:137`, `data_subset_refuter.py:152`, `bootstrap_refuter.py:240`). So the test has no size or power against the failures those refuters target. Below 100 draws it also rejects at twice its nominal rate |

### 3.2 Instruments beyond DoWhy (Eric: "this list may be incomplete")

| instrument | calculation | proposed | why |
| --- | --- | --- | --- |
| marginal sensitivity model (Γ) bounds, point treatment | doubly sharp and doubly valid ATE bounds (Dorn, Guo and Kallus 2025, Theorem 1, preprint read only; R4) | yes, Part H | the standard Γ-scale analysis, complementary to the R²-scale bound |
| pre-treatment negative-control outcome ("placebo in time") | the effect on an outcome measured before the first treatment is zero by time order | yes, point and longitudinal (Part C, 5.7) | time order gives the "no causal path" assumption |
| future treatment as a negative-control exposure | `A_{t+1}` has no causal effect on a control measured before it, by time order. The control is `Y_t` on a repeated-outcome panel and a declared `L_{t+1}` elsewhere (N2). The association is nonzero under feedback (when `A_{t+1}` reads the control). Under a declared no-feedback design (the treatment at `t+1` reads only `(W, Ā_t)`), the association given `(W, Ā_t)` is zero without unmeasured confounding, as for a negative-control outcome | yes, under the declared no-feedback design (Part C, 5.7.2) | the calculation is known under the declaration; the report prints the declaration |
| plasmode generated process | the g-formula of a generated law, by exact enumeration or a Monte Carlo truth | yes, point and longitudinal (Part E) | exact SE ratio and coverage readings (B2), and known truths for every policy |
| Rosenbaum bounds | randomization inference in matched designs | no (Eric, Q3) | no estimator produces matched sets |
| R `EValue` package | E-value conversions | comparator for `evalue` | exact parity of the conversions |
| `sensemakr`, DoubleML `sensitivity_analysis` | OVB | not adopted | `tests/canonical/omitted_variable_bound/README.md` already rejects both |

## 4. Part A: the interpretation gate

### 4.1 Design

1. **A registry of verdict evidence.** New module `src/cleverly/validation/_interpretation.py`
   holds `VERDICT_EVIDENCE`, a tuple of frozen `VerdictEvidence` rows: `instrument`, `rule`,
   `rung`, `theory` (a locator string), `study` (a registered study id and cell ids, required for
   L2 and L3 unless the reference is exact), `scope` (a frozen `CalibrationScope`), and
   `sentence` (the text the report may print). Data, not branches, as `ASSESSMENT_CAPABILITIES`
   is.
2. **The calibration scope (B3, N4).** `CalibrationScope` holds one field per axis that moves
   the size or power of a rule. A fit matches a row only when every axis matches.

   | axis | value on the fit | match rule |
   | --- | --- | --- |
   | method | `fitted_method` and the strategy (for example `CTMLE` greedy versus per-arm `oat`) | in the covered set |
   | parameter axis and estimand kind | for example `arm` ATE, `arm` log RR, `regime`, `msm` | in the covered set |
   | outcome family | Gaussian, binary, survival, competing, repeated | in the covered set; for the negative control, the control outcome's family |
   | treatment kind | binary, categorical, continuous; point or `T` nodes | in the covered set; the node count `T` must be a covered value |
   | learner fingerprints | the class name and the resolved parameters of each nuisance learner, read off the fitted learner (for example `do_early_stopping_` of `HistGradientBoosting*`), not the declared ones (N4) | every nuisance fingerprint in the covered set |
   | cross-fitting | enabled or not, and the fold count | in the covered set |
   | inference status | `influence_curve` and the others in `inference.md` | in the covered set |
   | known mechanism | which nuisances are declared known | in the covered set |
   | sample size (n4) | `n` and the effective sample size of the treatment weights | lower bound: at least the smallest cell `n`. Upper bound: none for GLM nuisances, because the covariate-count axis below bounds overfit. For a learner whose behaviour switches with `n`, at most the largest `n` at which the resolved parameters equal the cell's; for `HistGradientBoosting*` with `early_stopping="auto"` that is 10,000 (sklearn 1.9.1, `gradient_boosting.py:534`) |
   | covariate count over `n` (N4) | the number of adjustment columns (after encoding) divided by `n` | at most the cell's value |
   | minimum arm-by-outcome event count (N4) | binary and event outcomes: the smallest count of events, and of non-events, in any arm | at least the cell's value |
   | cluster count (N4) | the number of clusters, on a clustered fit | at least the cell's value. No short-study cell is clustered, so clustered fits stay descriptive |
   | arm or category count (N4) | the number of treatment levels | equal to a covered value |

   A fit outside the scope gets the descriptive form, and the report prints the covered
   configuration in one line, so the reader sees why. The scope sentence names the calibration
   law, `n` and learner, for example "calibrated on the `<study>` law at `n` = 2,000 with GLM
   nuisances" (N4). The reader then sees what "covered" means.
3. **Tri-state verdicts.** `RefutationTest.passed` becomes `bool | None`. `None` means
   descriptive. The test gets `rung` and `scope_sentence` fields. `RefutationResult.passed`
   becomes `bool | None`: `None` when any requested test is descriptive and none failed.
   `__bool__` raises `TypeError` on `None` (no compatibility shim; CLAUDE.md).
4. **Lookup at report time.** Each rule computes its statistic, then asks the registry. The
   matching row's sentence is the only interpretation text the test prints. Interpreting `detail`
   strings ("A large gap can indicate fold leakage") move into the rows.
5. **The combined report.** `_refute_item` maps any failed test to `FAILED`; else any descriptive
   test to `COMPLETED`; else `PASSED`.
6. **Study artifacts record configurations.** Each calibration study writes `cells.csv` with one
   row per cell and estimand (z4): every scope axis value as the fit recorded it (read off the
   fitted result, not off the declaration), the cell kind (size or power), the trial count, and
   the rule readings.
7. **Fast-suite enforcement.** `tests/unit/test_verdict_evidence.py` checks:
   - every L2 and L3 row that is not exact names a registered study, and that study's committed
     `cells.csv` passes the named cells (the fast tier already recomputes study verdicts from
     artifacts);
   - **scope containment**: for every row, every combination of its categorical axis values
     equals the recorded configuration of at least one named passing size cell **and** of one
     named passing power cell (N3). The row's lower `n` bound is at least the smallest cell `n`.
     An upper `n` bound exists only where item 2 requires one, and it is at most the cell
     bound (n4). The data-shape bounds hold against the cells' recorded values. A row wider than
     its cells fails. Mutation controls: copies of a real row with one extra learner
     fingerprint, with a smaller `n` bound, with a larger covariate-count bound, and with its
     power cell removed. The check rejects all four;
   - **empty-registry enforcement**: with `VERDICT_EVIDENCE` patched to empty, `refute` runs on
     every sweep kind and every `passed` is `None`. A rule that sets a bool outside the registry
     fails here;
   - every row's scope matches at least one sweep kind or study cell, so no row is dead.
8. **Docs audit.** Every reader-facing sentence that interprets a refute or sensitivity output
   is checked against the registry. A sentence without a matching rung is rewritten to the
   numbers-only form. The grep list: `docs/**/*.md`, `docs/examples/*.ipynb`, docstrings in
   `validation/` and `sensitivity/`, for `passed`, `refute`, `robust`, `explain away`, `fails`.

### 4.2 Rules replaced in Part A (study-backed verdicts wait for the short-study follow-ups)

| test | statistic | reference under the null | source of the reference |
| --- | --- | --- | --- |
| `placebo` | `t = mean_r d_r / (sd_r d_r / sqrt R)`, `d_r = psi*_r - null`, log scale for ratios. Descriptive beside it: the scale ratio `mean_r se*_r / sd_r psi*_r` | `t_{R-1}` given the data | i.i.d. draws given the data (by construction) and the one-sample t: a standard step. Conditional normality and negligible conditional bias are measured by the short studies, not proved (5.1.3) |
| `subset` | `rho = sd_r(psi_r) / (SE * sqrt((n/m - 1) n/(n-1)))`, `m` the drawn size, log scale for ratios; both tails at `alpha/2` | `(R-1) rho^2` approximately `chi^2_{R-1}` given the data | finite-population sampling of an asymptotically linear statistic; independent subsets give uncorrelated deviations given the data (5.3) |
| `negative_control_outcome` | `z = (psi_nc - null) / se_nc`, and the fit's own interval | `N(0, 1)` under the declared negative-control assumptions | the fit's interval; its size equals one minus its coverage on the control law |
| `dummy_outcome`, `simulated_outcome` (held design) | bias `mean_r psi_r - T` with Monte Carlo SE. SE ratio and coverage only where the covariate part of the target's influence curve is identically 0 on the generated law (5.5). Each reading is judged against its equivalence band (4.2.1) | exact: draws are i.i.d. given `(W, A)` | the generated law |
| plasmode (new) | bias, SE ratio `mean se_r / sd psi_r` with its delta-method interval, coverage with the exact Clopper-Pearson interval, each against its band (4.2.1) | exact: draws are i.i.d. | the generated law, `W` resampled (5.6) |
| `random_common_cause` | paired shift `mean_r (psi_r^noise - psi_n) / SE`, each noise refit run with the original fit's seed (Rev 4), and its spread. The seed-only spread `sd_r psi_r^base / SE` is opt-in (`seed_spread=True`) | none claimed | descriptive (5.2). The noise-column generated-outcome report is the calibrated option |
| `bootstrap_stability`, `bootstrap_measurement_error` | movement against a same-seed full-data refit, and the spread | none claimed | descriptive (5.4) |

#### 4.2.1 Equivalence bands for the generated-outcome and plasmode readings (N1)

An exact reference fixes the sampling law of each reading. It does not make an exact null true. No
finite-sample estimator has bias exactly 0 or SE ratio exactly 1. So each reading is an
equivalence test: it passes when its 95% interval lies inside its band.

| reading | interval | band | passes when |
| --- | --- | --- | --- |
| bias | `bias ± 1.96 sqrt(sd²/R + Var_MC(T))` | `[-0.20 SD, +0.20 SD]`, `SD = sd_r psi_r` | the interval is inside the band |
| SE ratio | delta method on `log mean se_r - log sd_r psi_r`, from the joint sample moments of `se_r` and `(psi_r - mean psi)²` | `[0.85, 1.15]` | the interval is inside the band |
| coverage | two-sided Clopper-Pearson | `[0.88, 0.99]` | the interval is inside the band |

The verdict of the report is the conjunction of the readings it prints. The coverage band is
looser than the SE-ratio band. Under normality an SE ratio of 0.85 gives coverage 0.904, so the
coverage reading catches heavy tails, and the SE-ratio reading catches scale error. A plasmode with
a Monte Carlo truth sets `N_truth` so that `sqrt(Var_MC(T)) ≤ 0.02 SD`.

**Default `R` (design test in Part A).** The default `R` is the smallest value at which a perfectly
calibrated estimator passes all three readings with probability at least 0.90. A stub estimator
gives `psi_r = T + b·σ + σ Z_r` and `se_r = c σ sqrt(χ²_50 / 50)` (SE noise CV about 0.1). Command:
`/home/user/cleverly-tmle/.venv/bin/python -I /tmp/claude-0/x82-rev3/n1_bands.py` (exit 0,
20,000 replicates per row). Output:

```text
bands: |bias| <= 0.2 SD; SE ratio in [0.85, 1.15]; coverage in [0.88, 0.99]; 20000 replicates per row
calibrated stub (b=0, c=1): P(pass) per reading and joint
  R=100: bias 0.0319  SE ratio 0.1678  coverage 0.3318  joint 0.0026
  R=200: bias 0.6090  SE ratio 0.6975  coverage 0.8240  joint 0.3741
  R=300: bias 0.8682  SE ratio 0.9052  coverage 0.9654  joint 0.7706
  R=400: bias 0.9590  SE ratio 0.9730  coverage 0.9957  joint 0.9311
  R=500: bias 0.9869  SE ratio 0.9930  coverage 0.9993  joint 0.9796
  R=600: bias 0.9963  SE ratio 0.9979  coverage 1.0000  joint 0.9941
stubs at R=400: P(pass) per reading and joint
  SE ratio 0.97: bias 0.9580  SE ratio 0.9473  coverage 0.9790  joint 0.8991
  SE ratio 1.05: bias 0.9589  SE ratio 0.7581  coverage 0.9940  joint 0.7288
  SE ratio 0.85 (mutation): bias 0.9587  SE ratio 0.0210  coverage 0.1928  joint 0.0184
  SE ratio 1.20 (mutation): bias 0.9576  SE ratio 0.0010  coverage 0.5615  joint 0.0009
  bias 0.10 SD: bias 0.5155  SE ratio 0.9716  coverage 0.9961  joint 0.4995
  bias 0.35 SD (mutation): bias 0.0000  SE ratio 0.9725  coverage 0.9262  joint 0.0000
b2.py plasmode reading (SE ratio 0.9714, 95% delta interval [0.9495, 0.9938]) inside [0.85, 1.15]: True
```

| decision | value | reason |
| --- | --- | --- |
| default `R` when requested (`DEFAULT_OUTCOME_REPLICATES`, now 100; opt-in per Rev 4) | 400 | joint pass 0.931 for a calibrated fit. `R = 300` gives 0.771 |
| below `R = 400` | the readings print at L1, with the reason "R below the calibrated minimum of 400" | at `R = 100` a calibrated fit passes with probability 0.003 |
| calibrated defects | SE ratio 0.85 and 1.20; bias 0.35 SD | joint pass 0.018, 0.0009 and 0.0000 |
| what the band tolerates | SE ratio 0.97 passes with probability 0.90; bias 0.10 SD passes with probability 0.50 | the readings check gross miscalibration, not ±0.02 |

The cost moves to the user: `R = 400` refits of the user's fit. These readings are opt-in (Rev 4),
and Part A's docs state the cost.

With these bands, the generated-outcome and plasmode readings reach L2 in Part A without a family
study, because their reference is exact on the generated law. Their scope sentence says so: "on
the generated law named here, within the bands of 4.2.1; your own outcome law is not this one".

### 4.3 Part A tests

| test | witness | mutation control |
| --- | --- | --- |
| subset reference | on a fixed sample with the HT statistic at a known `g`, the SD over all `C(n, m)` subsets equals `SE * sqrt((n/m - 1) n/(n-1))` to float tolerance (`rtol=1e-12`). The review's check: 0.496799 against 0.496799 | the old `sqrt(1/f)` reference fails it; a reference with `f` in place of `m/n` fails it at an `n` where `m != f n` |
| subset fold slice | on a cross-fitted fit, the subset refit's fold label of each drawn unit equals its original label | a refit that redraws folds fails it |
| placebo `t` | on a two-arm fixed sample with difference in means, the exact permutation mean of `psi*` is 0 (enumeration at `n = 12`) | a stale-row mutation (a declared share of rows keeps its treatment) shifts the permutation mean by a computed nonzero amount, and `t` reads it |
| placebo draw law | `placebo_mode="draw"` on a continuous dose keeps every drawn value inside the observed support | a N(0, 1) draw fails it |
| held-design generated outcome | a stub estimator returns `T + b + e_r` with `e_r` of known SD. The report recovers `b` and the SD exactly. On a level target the report withholds SE ratio and coverage. A worked value prints why: with a perfect unconditional SE the held-design ratio would be `sqrt(1 + Var_n(Qbar'_a(W)) / E_n[H^2 sigma^2])` (1.182 predicted, 1.190 measured in the B2 check of 8.4) | a report that prints SE ratio and coverage on a held design for a level target fails the test |
| covariate-part check | the generated law `f(W) + tau A + eps` with a difference contrast has a zero covariate part (named floor `1e-12`); `f(W) + tau(W) A + eps` does not | a check that reads `tau` only, not `tau(W)`, fails the second law |
| plasmode | a stub with perfect SE on a resampled-`W` law passes the SE-ratio band. The exact truth equals a brute-force enumeration over the `n` support points | a plasmode that holds `W` fixed fails the SE-ratio witness |
| equivalence bands and default `R` (N1) | the design test recomputes 4.2.1 at a fixed seed: joint pass at least 0.90 at `R = 400`, and below 0.90 at `R = 300`. A stub at SE ratio 0.97 passes at the fixed seed | stubs at SE ratio 0.85 and at bias 0.35 SD fail at the fixed seed. A rule that asks "the interval contains 1" fails the 0.97 stub |
| placebo `t` degenerate cases (n7) | a stub whose `d_r` are all 0 (`sd_r d_r` below the floor of 5.1.3) prints descriptive with the reason "the estimate does not move with the treatment" | a stub with a constant nonzero `d_r` reads `failed`; a rule that divides by zero raises instead and fails the test |
| placebo on a known-mechanism fit (n2) | the refit receives the placebo law's exact mechanism (the marginal share, or the kernel `K`). Its `fitted_method` and inference status equal the original fit's | a refit that drops the known mechanism and re-estimates it (today's `refute.py:2187-2190`) changes the inference status and fails |
| MSM tensor and learned-rule placebo (n3) | the exact enumeration of 5.1.4, and a learned-rule contrast of exactly 0 on an enumerated placebo law | 5.1.4's non-tensor mutation; a learned-rule reference value that uses a different fold average fails |
| paired shift | a learner that ignores the appended column exactly gives a paired shift of exactly 0 on an unseeded cross-fitted fit | the rev 1 unpaired shift (fresh seed against the original) is nonzero on the same fit |
| tri-state and registry | 4.1 item 7 | 4.1 item 7 |

## 5. Theory of each instrument

Each subsection states the target on the perturbed law, the statistic, its reference
distribution, what a rejection can indicate, and what it cannot.

### 5.1 Placebo treatment

#### 5.1.1 Point treatment

**Perturbed law.** Replace the treatment column by a uniform permutation (`permute`, default) or
by i.i.d. draws from its empirical marginal (`draw`). Whole clusters are permuted when treatment is
cluster-constant. With missing treatment, the permutation runs among the rows that record a
treatment. Then `A'` is independent of `(W, Delta, Y)` given the data.

**Known mechanism (n2).** Today `refute` drops a declared known mechanism and re-estimates it
(`refute.py:2187-2190`). That turns a known-mechanism fit into another configuration, for example
a DR-TMLE under H2 into an estimated-`g` DR-TMLE. The placebo law's mechanism is known exactly: the
empirical marginal share (point), or the kernel `K` (longitudinal, 5.1.2). The refit receives that
mechanism as its known mechanism. A witness checks that the refit's `fitted_method` and inference
status equal the original's (4.3).

**Target.** Every conditional expectation that the identifying functional takes given `A'` drops
`A'`. So every identified counterfactual mean equals one functional of the observed law, and every
contrast of two treatment values, regimes or policies is exactly null: zero for differences and
attributable fractions, one for ratios. This covers MAR outcomes, missing treatment, CDE, dynamic,
stochastic, MTP and incremental policies, and SNMM blips. A level has no constant null, so the
placebo reads contrasts only.

**Learned rules (M4).** Under the placebo law, `E[Y | A', W] = E[Y | W]`. So the value of any rule
`d`, learned or fixed, is `E[E[Y | W]] = E[Y]`. Each learned-rule contrast (the fold-average value
of the learned rules against a reference value) is therefore exactly null, whatever rule each
training fold learns. The placebo needs no frozen-rule replay. The target is the fold-average value
of rules that are fixed given their training folds, so the C3 non-regularity of the optimal value
does not enter. Subset, random common cause and generated outcomes keep the frozen-rule replay
(Part F).

**Learned-rule reference (rev 4 amendment, 2026-10-22).** The shipped learned-rule parameter is the
level `ey_learned_rule`; no learned-rule contrast exists until X11 (c). The placebo therefore
reads the level against a reference fixed by the data: `d_r = psi*_r - Ybar`, where `Ybar` is
the sample mean of the outcome (the weighted mean on a weighted fit, unit-level on a clustered
fit). `Ybar` is constant across permutations, so the `t` rule of 5.1.3 applies unchanged. Under the
placebo law the value of every rule is `E[Y]`, and `Ybar` estimates it. On a fit with missing
outcomes, `Ybar` is not a valid reference under MAR, so the reading prints descriptive with that
reason. Witness: on an enumerated placebo law, the fold-average learned-rule value equals `Ybar`
exactly for an IPW value with marginal `g` and a rule held fixed (exact enumeration over permutations). Mutation control: an unweighted `Ybar` on a weighted
fit fails it. When X11 (c) ships a contrast, the contrast reads the plain null.

Registry rows use the package's treatment kind names (`discrete`, not `binary`).

**R1 and the reading.** In observational data the permutation null is `A ⟂ (W, Y)`, not ATE = 0
(R1 derivation). The report says: "This checks that the estimator returns the null when treatment
is independent of covariates and outcome. It does not test the effect, and it says nothing about
confounding in your data."

#### 5.1.2 Longitudinal treatment (B1)

A whole-trajectory permutation gives an at-risk unit the `nan` treatment of a donor who left
earlier (`longitudinal/data.py:393`, `:2124-2126`). Stratifying by follow-up pattern makes `A'`
depend on the event process and loses the null. Rev 2 uses a drawn trajectory.

**Construction.**

1. Fit a covariate-free first-order Markov kernel `K` to the observed treatments among units at
   risk: `P(A_1 = a)` at node 1, and `P(A_t = a | A_{t-1} = a')` at each later node, from the
   at-risk rows that record both. Binary and categorical treatments use empirical frequencies.
   A continuous dose uses i.i.d. draws from the at-risk empirical marginal at node 1, and for
   later nodes the observed node-`t` dose of the at-risk unit whose node-`(t-1)` dose is nearest
   in value, the lower one when two neighbours tie (a value-matched donor; C1 code, PR #391). While the donor is at risk, the donor is the unit whose own
   dose matches, so the draw is in effect a resampled observed dose trajectory. The donor is
   chosen without reading the receiving unit's non-treatment variables, so the proof below holds
   (n10).
   Cluster-constant treatments draw per cluster. Vector and mixed treatment nodes (`node_kinds`
   "mixed") have no kernel. Their placebo is refused with the reason "no Markov kernel for a
   vector or mixed treatment node" (n10).
2. For each unit draw a full trajectory `Ā'* = (A'_1, ..., A'_T)` from `K`, independently of the
   panel and of the other units.
3. Mask: set `A'_t = nan` wherever the observed `A_t` is `nan`. In cleverly a longitudinal `nan`
   treatment means the unit is not at risk (`longitudinal/data.py:385-393`, `:2113-2126`). Every
   other column is unchanged.

**Proof of the exact null.** Write `O⁻` for every non-treatment variable of the panel: `W`, each
`L_t`, each `C_t`, each event or outcome. The at-risk pattern is a function of `O⁻`. Given the
data, `Ā'*` is independent of `O⁻`, so the placebo law factorizes as `P(O⁻) × K(Ā'*)`.

1. Claim: under this law each sequential regression `Q_t` depends on the history only through its
   non-treatment part `h⁻_t`. At `t = T + 1`, `Q = Y` is a function of `O⁻`.
2. Suppose `Q_{t+1}` is a function of `O⁻`. Then
   `E[Q_{t+1} | h⁻_t, ā'_t, at risk, uncensored] = E[Q_{t+1} | h⁻_t, at risk, uncensored]`,
   because `Ā'*` is independent of `O⁻` and the conditioning events are functions of `O⁻`.
3. So `Q_t` is free of `ā'_t`. Any policy integrates `Q_t` over a law for `a_t` given `h_t`
   (static, dynamic, stochastic, MTP, or the incremental tilt of `K`). That integral returns
   `Q_t` unchanged.
4. By induction, every policy has the value `E[Q_1(W)]`, and every policy contrast is exactly 0
   (1 for ratios). Each cause-specific hazard in a competing-risk panel and each outcome in a
   repeated panel is a function of `O⁻`, so the same steps apply. SNMM blips are 0. ∎

The masking does not break the factorization, because the mask is a function of `O⁻`. The
identification needs `K(ā) > 0` for each regimen's sequence. The first-order kernel keeps the
observed persistence, so `always` has `P(A'_1 = 1) ∏_t P(1 | 1)`, close to its observed share.

**Rejected alternative.** Per-node permutation among units at risk is also exact, but it makes
`A'_t` independent of `A'_{t-1}`. The positivity of `always` and `never` then falls to
`∏_t p_t`, which inflates the placebo SE and moves size. The Markov kernel avoids that.

**Exact check (8.4, script `b1.py`).** A two-node survival panel with censoring, an absorbing
event, and a time-varying `L_2` that reads `A_1`. The placebo law, enumerated exactly, gives
`risk(always) = risk(never) = risk(1, 0) = 0.497468068021`, contrast exactly 0. The mutation that
draws `A'_1` with a probability that depends on the follow-up pattern gives a contrast of +0.384.

**Part C witnesses.** The exact enumeration above as a fast test on the package's construction;
a panel with early censoring and events, where every masked cell is `nan` exactly when the
observed treatment is; and two mutation controls: the whole-trajectory permutation (fails the
`nan` validity check) and the pattern-stratified draw (fails the exact null).

#### 5.1.3 Statistic and reference (M2, R1)

**Rule.** `t = mean_r d_r / (sd_r d_r / sqrt R)` against `t_{R-1}`, two-sided at `alpha = 0.05`,
`R = 20` by default (Rev 5).

**What is exact.** Given the data and the fit's seed, the permutations are i.i.d., so the `d_r` are
i.i.d. The t reference then holds exactly for normal draws, and the t-test is robust to moderate
non-normality at `R = 20`. The null of the test is `E[psi* | data] = null`: the estimator's
conditional mean on the permuted law equals the exact target. That is the property the placebo is
meant to check.

**What is not proved.** R1 found no theorem for AIPW, TMLE or DML refit on each permutation.
Chung and Romano (2013, *Ann Stat* 41(2), Theorem 2.2; published, read) covers studentized
two-sample permutation tests of asymptotically linear functionals estimated separately per sample.
A pooled refit with nuisances is outside it. Two conditions therefore rest on measurement: that the
permutation law of `psi*` is close to normal, and that a correct estimator's conditional bias is
small against its permutation SD. The short studies (8) measure the resulting size on each
covered configuration, against gross miscalibration only. The registry's `theory` field says this
in one line (8.5).

**Degenerate draws (n7).** The `t` is 0/0 when every `d_r` is 0, and ±∞ when the `d_r` are a
nonzero constant. The rule uses a named floor: `sd_r d_r ≤ 1e-12 · SE` (AGENT-BRIEF "Near-zero
comparisons"). A fit with no SE uses `1e-12 · max(1, |psi_n|)`. Below the floor, a constant zero
`d` prints descriptive with the reason "the estimate does not move with the treatment". A constant
nonzero `d` reads `failed`. Both cases have a witness (4.3).

**Why not the studentized `zbar` (rev 1).** It needs the fit's SE to be valid on the permuted law,
which is the unproved studentization step, and it fails on fits whose SE has no validity theory
(C-TMLE selector paths, baselines with data-adaptive learners). The t rule needs no SE. The scale
ratio `mean se*_r / sd psi*_r` prints beside it as a descriptive check.

**Check (8.4, script `m2.py`).** AIPW with logistic `g` and linear `Q`, refit on each of 20
permutations, 2,000 data sets per row, confounded laws:

| `n` | outcome law | SE-free t size | `zbar` size | median scale ratio |
| --- | --- | --- | --- | --- |
| 300 | linear | 0.0510 | 0.0510 | 1.010 |
| 1,000 | linear | 0.0475 | 0.0425 | 1.017 |
| 1,000 | misspecified `Q` | 0.0450 | 0.0460 | 1.014 |

Each size has a Monte Carlo SE of about 0.005. This is plan evidence, not registry evidence.

**A rejection can indicate** an implementation fault that keeps information from the original
treatment (a cached column, a leaked fold, a misdefined estimand), or an estimator that is biased
on the permuted law at this `n`. **It cannot indicate** anything about confounding in the original
data.

#### 5.1.4 MSM coefficients (M4)

Under the placebo law the counterfactual mean is `m(a, V) = E[Y | V] =: q(V)` for every `a`. The
MSM coefficient is `beta_null = argmin_beta sum_a E[h(a, V) (q(V) - phi(a, V) beta)^2]`.

- **Exact zero.** With a product weight `h(a, V) = h1(a) h2(V)` and a tensor design
  `phi = psi1(a) ⊗ psi2(V)` whose `psi1` contains an intercept, `a` and `V` are independent under
  the weighting measure. The projection of `q(V) · 1` is `1 ⊗ (P_V q)`. Every coefficient on a
  term with a non-intercept `psi1` factor is therefore exactly 0. The t rule applies, and the cell
  can reach V. This holds for point and longitudinal MSMs.
- **Other designs and weights** (for example a stabilized weight `g(a | V)`, or a design such as
  `(1, a, aV)`). `beta_null` is a projection of the estimable regression `E[Y | V]`. The report
  computes `hat beta_null` and prints it beside the permutation mean (L1, descriptive). It claims
  no verdict. The estimate is a fixed offset shared by all `R` draws, so the t rule does not apply.
  A z rule would need the joint law of the permutation centre and `hat beta_null`, which share the
  data. That joint law is not derived.
- **Witness.** Exact enumeration on a finite law: a tensor design with a product weight gives
  treatment coefficients of exactly 0. The design `(1, a, aV)` gives a nonzero `beta_null` that
  equals the computed projection. Mutation control: a report that uses 0 as the null for the
  non-tensor design fails the witness.

### 5.2 Random common cause (noise covariate)

**Perturbed law.** Append an independent standard-normal column to the baseline covariates
(point and longitudinal), and optionally one to each node's time-varying block (longitudinal).

**Target.** Unchanged exactly.

**Statistic (M6, Rev 4).** Each noise refit `r` uses the original fit's seed and therefore its
folds, with a fresh noise draw. The original fit is the paired baseline, so the default costs `R`
refits, not `2R`. The paired shift is `mean_r (psi_r^noise - psi_n) / SE`, with its spread. With
`seed_spread=True` the check adds `R` baseline refits at fresh seeds and prints the seed-only
spread `sd_r psi_r^base / SE`, so the reader can see how much movement fold noise alone gives.

**Why descriptive.** The efficient influence function with the noise column equals the one
without it, so the shift has a degenerate limit. Its finite-sample law is set by the learner's
instability. No rule has a stated size for every learner and law.

**Calibrated option (review).** The generated-outcome and plasmode reports (5.5, 5.6) run on the
data with the noise column appended. Their references are exact, so they measure whether the
irrelevant column degrades bias, SE ratio and coverage on a generated law. This reaches L2.

### 5.3 Data subset

**Perturbed law.** Draw `m = max(20, int(f n))` units without replacement (`refute.py:2224`),
whole clusters on a clustered fit and whole trajectories on a longitudinal fit, and refit. A
cross-fitted refit keeps each drawn unit's original fold label (m12). Fold sizes then vary
slightly, and no split is redrawn.

**Target.** Unchanged.

**Reference.** For an asymptotically linear estimator with influence curve `D`,
`psi_S - psi_n ≈ (1/m) Σ_{i∈S} D_i - (1/n) Σ_i D_i`. Given the data, the variance over random
subsets is `σ²_D (1/m - 1/n) n/(n-1)`. So the reference SD is `SE * sqrt((n/m - 1) n/(n-1))`
(m2). Independent subsets give uncorrelated deviations given the data. So `(R-1) rho²` is
approximately `chi²_{R-1}`. Both tails are read at `alpha/2`: a large `rho` reads "the estimator
varies more than its SE says", and a small `rho` reads "the SE is too large". The review's check
(`checks.py`, DiM, `n = 2,000`, `R = 20`, 2,000 data sets) gives mean 18.958 (19), variance 37.45
(38) and two-sided rejection 0.0485.

**Finite-sample departure.** The refit's nuisances train on fewer units, so a remainder of order
`o_p(n^{-1/2})` remains. The study measures it on each covered configuration.

**Applies where** the fit's SE has validity theory and no linear-remainder exposure (5.13).
Elsewhere `rho` prints as descriptive.

**A rejection can indicate** a mis-sized standard error for this fit, or influential units.
**It cannot indicate** bias.

### 5.4 Bootstrap (with and without measurement noise)

**Without noise (`bootstrap_stability`).** R2 found no published result for a refit bootstrap of
cross-fitted TMLE or DML, or for copies of one unit that fall in different folds. The construction
therefore keeps every copy of a unit in the fold of the original unit, so no copy trains the
nuisance that predicts another copy. That removes the known defect. It does not supply a theorem,
so the draws stay descriptive (L0): the spread, and the shift against a same-seed full-data refit
(M6). `subset` is the calibrated stability check.

**With noise (`bootstrap_measurement_error`).** The noise changes the target (attenuation toward
the confounded contrast), so "the draws include the original estimate" is a sensitivity
description. It stays L0, and its scope sentence names the declared noise. The same fold rule
applies.

### 5.5 Generated outcomes on the held design (B2, M5)

#### 5.5.1 Point treatment, and longitudinal end-of-study outcomes

**Perturbed law.** Keep `(W, A)` (point) or `(W, L, A, C)` (longitudinal); replace `Y` by a draw
from a declared process with a known target `T`: independent noise, or `f(W) + τ(W)·A + ε`, or the
binomial and other-family versions of Part E.

**What is exact.** Given the held columns, the `R` draws are i.i.d. The truth is the
sample-conditional functional, for example `T = mean_i f(W_i) + τ` for a level under `a = 1` with
constant `τ`. So the bias `mean_r psi_r - T` and its Monte Carlo SE are exact for every target. The
bias is an L2 reading by construction.

**What is not exact.** The fit's SE estimates the unconditional variance, which includes the
variance of the covariate part `D_W` of the influence curve, for example `Qbar'(a, W) - psi` for a
level. Given the held `W`, that part is fixed. A correct estimator then reads an SE ratio above 1
and over-coverage. The B2 check (8.4, script `b2.py`) reproduces it: a known-`g` AIPW of
`E[Y^1]`, `n = 1,000`, 4,000 draws gives SE ratio 1.190 and coverage 0.978.

**Choice (best theory).** The held design reads SE ratio and coverage only where `D_W` is
identically 0 on the generated law. The code checks this from the generated law (4.3): the target
is a difference contrast (ATE, ATT, ATC, a static-regimen difference) and the generated effect is
constant in `W`. Then the conditional and unconditional first-order variances coincide. Everywhere
else the held design reads bias only, and SE ratio and coverage come from the plasmode (5.6),
whose reference is exact.

The rejected alternative compares the draw SD with a conditional SE built from the fit's
estimated influence-curve coefficient on `Y` and the generated `σ²`. That reference is first order
and rests on an estimated coefficient, so it is not exact. The plasmode is exact. The held-design
bias reading stays, because it keeps the user's design exactly.

**Longitudinal policies.** A noise outcome gives every policy contrast the exact null 0, with
censoring, because the outcome is independent of everything. A process
`f(W) + Σ_t τ_t A_t + ε` gives a static regimen `ā` the exact level `mean_i f(W_i) + τ·ā`, because
`Y'` reads no `L`. A dynamic, MTP, stochastic or incremental policy reads `L` or the natural
treatment, whose law under the policy is unknown when `L` is held. Those use the plasmode.

#### 5.5.2 Survival, competing risks and repeated outcomes (M5)

The held history ends at each unit's original exit (`data.py:386-393`). The held-history form
therefore changes the observation process, not only the outcome:

1. Recode the original exit as censoring. In cleverly the censoring row at `t` means "still under
   observation after time `t`" (`longitudinal/data.py:15`, `:399`). A unit whose original record
   ends by an event at node `t_e` is censored at node `t_e` (`C_{t_e} = 0`). It keeps `L_{t_e}`
   and `A_{t_e}`, its generated outcome is not observed at `t_e`, and its later nodes stay `nan`
   (z1, revised). The container needs `L_{t+1}` and `A_{t+1}` for a unit uncensored after `t`,
   and an evented unit has neither, so the earlier "draw `Y'_{t_e}`, censor from `t_e + 1`"
   form has no slot (part C3b finding). The recode drops one node per original event. The
   report gives the uncensored share per node, and the scope text names the dropped node.
   An enumerated-law witness checks that the truth with the recode equals the truth without
   censoring. Original censoring is kept.
2. Generate the event at each node while the unit is under observation, from a declared hazard
   `λ_t(W, ā_{1:t})` (survival), cause-specific hazards `λ_{j,t}(W, ā_{1:t})` (competing risks),
   or an outcome `f_t(W) + τ_t · ā_{1:t} + ε_t` (repeated). The generated process reads only `W`
   and the treatments, and uses fresh noise.

**Why the censoring is at random.** The original exit depends on `(W, L̄, Ā)` and on the original
noise. The generated event depends on `(W, Ā)` and on fresh noise. So the generated event is
independent of the recoded censoring given the observed past, which is the condition the estimator
assumes.

**Exact truth for a static regimen `ā`.** Survival: `S_ā(t) = mean_i ∏_{s ≤ t} (1 - λ_s(W_i, ā_{1:s}))`.
Competing risks: `F_{j,ā}(t) = mean_i Σ_{s ≤ t} S_ā(s-1 | W_i) λ_{j,s}(W_i, ā_{1:s})`. Repeated:
`mean_i f_t(W_i) + τ_t · ā_{1:t}`. These levels and their contrasts have a covariate part, so the
held design reads bias only (5.5.1). Dynamic, MTP, stochastic and incremental policies use the
plasmode.

**Cost of the recoding.** More censoring lowers the uncensored positivity. The report prints the
uncensored share at each node beside the result.

**Witness.** Exact enumeration on a finite law in which the original event reads `L`: the
g-formula of the recoded panel equals the closed-form truth. Mutation control: a generated hazard
that reads `L_t` breaks the closed form, and the witness fails.

**A failure can indicate** bias of this estimator on a law with your design. **It cannot indicate**
that your own estimate is biased.

### 5.6 Plasmode generated process (B2, R5)

R5 found no precedent that generates a time-varying treatment and confounder history. The
plasmode is therefore new. Its correctness rests only on the exact or Monte Carlo g-formula of the
generated law. The point form follows the design of Franklin, Schneeweiss, Polinski and Rassen
(2014, *CSDA* 72; AM read): bootstrap-resampled covariates with generated outcomes.

**Point law.**

1. Draw `W*_1, ..., W*_n` i.i.d. from the empirical law of the observed `W` (whole clusters on a
   clustered fit).
2. Draw `A*` from a declared frozen treatment model fitted once to the data (a GLM by default,
   with the fit's positivity bounds), or from a declared known mechanism. Draw the observation
   indicators from frozen models where the fit has a MAR outcome or a missing treatment.
3. Draw `Y*` from the declared outcome process with its injected effect.

The units are i.i.d. draws from a discrete law. Two units can share a `W` value, but their `A` and
`Y` are fresh, so they are independent units. Cross-fitting therefore has no duplicated-unit
problem (contrast R2).

**Exact truth.** The covariate law is the empirical law, so every target is a finite sum over the
`n` support points. For example the level under `a` is `(1/n) Σ_i Qbar'(a, W_i)`. Targets that read
the mechanism (incremental, MTP natural value) use the frozen model. No Monte Carlo error enters.

**Longitudinal law.** `W` as above. Each node's `L_t`, `A_t`, `C_t` and event from declared kernels
fitted once to the data (a GLM per node, coefficients frozen), with a declared effect in the
outcome kernel. The truth is the sequential g-formula of the generated law for each declared
policy: by exact enumeration when every time-varying node is discrete, else by a Monte Carlo truth
with `N_truth` histories per support point.

**Monte Carlo truth error (m10).** The bias test uses the denominator
`sqrt(sd_psi^2 / R + Var_MC(T))`, where `Var_MC(T)` is the truth's own Monte Carlo variance. The
report prints both terms.

**Reference.** Exact: draws are i.i.d., so bias, SE ratio (delta-method interval) and coverage
(Clopper-Pearson) have exact Monte Carlo references. The fit's SE targets the unconditional
variance on this law, so the SE ratio and coverage target the right quantities. Each reading is
judged against its band (4.2.1), not against an exact null. The B2 check gives SE ratio 0.9714
with 95% interval `[0.9495, 0.9938]` and coverage 0.9457 on 4,000 draws. That interval excludes 1,
so an exact-null rule would fail this correct estimator (N1). It lies inside `[0.85, 1.15]`, so the
band reads `passed`. The held design read 1.190 and 0.978 on the same law.

**Scope.** Operating characteristics on a law fitted to resemble yours. The plasmode does not
estimate your law's truth.

### 5.7 Negative-control outcome and exposure

**Perturbed law.** None. The fit is repeated with a declared negative-control outcome in place of
`Y` (5.7.1). Or, in the exposure form, a point-treatment fit takes `A_{t+1}` as the treatment and a
declared control as the outcome (5.7.2).

#### 5.7.1 Negative-control outcome, including the pre-treatment form

The pre-treatment control is measured before the first treatment node. The code refuses two cases
(m6):

- the control is in the primary fit's adjustment set: the control fit would lose a measured
  confounder and give a false alarm by construction;
- the control is nearly a function of the adjustment set: the cross-fitted residual variance of the
  control on the adjustment set is below a declared floor (default 1% of its variance). The
  estimate is then 0 because the component vanishes, not because confounding is absent.

Nonzero witness: a control with residual variance above the floor and a shared unmeasured
confounder of declared strength gives a nonzero estimate that the rule detects.

**Declaration (n8).** The report prints three assumptions: no causal path from treatment to the
control (time order gives it); the same confounding structure as the primary outcome; and the
control does not affect treatment given `W`. The third matters. A lagged outcome that drives
treatment and is outside the adjustment set gives a nonzero target with no unmeasured confounding.

#### 5.7.2 Future treatment as a negative-control exposure (N2)

**Declaration.** No feedback: the treatment at `t + 1` reads only `(W, Ā_t)`. The report prints the
declaration. The code cannot check it.

**The control.** The rev 2 control `Y_t` is wrong on two panel kinds. Past an absorbing event the
treatment is `nan` (`node_present`, `longitudinal/data.py:2113-2126`). So on a survival or competing
panel every unit with a recorded `A_{t+1}` has `Y_t = 0`. The control is then constant, its
estimate is exactly 0, and the test passes on every law. An end-of-study panel has no `Y_t` for
`t < T`. Rev 3 chooses the control by panel kind:

| panel | control | why it is valid |
| --- | --- | --- |
| repeated outcomes | `Y_t` | a repeated outcome is not absorbing, so it varies among the units at risk at `t + 1` |
| survival, competing risks | a declared time-varying covariate `L_{t+1}` | `L_{t+1}` precedes `A_{t+1}` in the node order. Under the declaration `A_{t+1}` does not read it |
| end-of-study | a declared `L_{t+1}` | as above |
| `T = 1`, or no time-varying covariate on a non-repeated panel | refused: "no valid control for the future-treatment exposure" | no control exists |

**Fit.** A point-treatment fit of the control on `A_{t+1}`, adjusted for `(W, Ā_t)`, on the units
at risk and uncensored at node `t + 1`. The default node is `t = 1`, which has the largest analysis
set. The user may declare another `t`. One call reads one node, so no multiplicity arises.

**Target.** Under the declaration, with no unmeasured common cause of `A_{t+1}` and the control,
`A_{t+1}` is independent of the pair (control, at-risk indicator) given `(W, Ā_t)`. Weak union then
gives independence of `A_{t+1}` and the control given `(W, Ā_t)` on the analysis set. So the target
is 0 (a standard step). Under feedback the target is not 0.

**Refusal of a constant control.** The code refuses the construction when the control is constant
on the analysis set: one distinct value, or a variance at most `1e-12 · max(1, mean²)`. The reason
reads "the control is constant on the analysis set, so its estimate is 0 by construction".

**Witness and mutation control.**

| check | expected |
| --- | --- |
| nonzero witness: a panel with an unmeasured `U` that drives `A_2` and `L_2` and nothing else, with the `U` strength set so the bias is at least 3.6 control SE | at the fixed seed the rule reads `failed` |
| the same panel without `U` | the estimate is within its interval of 0 |
| mutation: the `Y_t` control on a survival panel | the constant-control refusal fires. With the refusal disabled the estimate is exactly 0 and the rule reads `passed` on the confounded panel, which shows why the refusal exists |
| mutation: an `L_{t+1}` that the treatment at `t + 1` reads | the witness without `U` reads a nonzero estimate, so the declaration is load-bearing |

**Scope.** The control fit is a point-treatment TMLE fit. The point TMLE cell whose outcome family
matches the control's family covers it (T1 Gaussian, T2 binary; 8.5).

#### 5.7.3 Rule and reading

**Rule.** The fit's own interval excludes the null. Its size equals one minus the interval's
coverage on the control law. The L2 evidence is therefore a study cell on a declared valid control
law (B3), with the control's outcome family as a scope axis. Coverage on the primary law does not
count. L3 adds the declared assumptions. A failure then reads "residual confounding of the primary
outcome, or an invalid control", and never one of the two alone. For the exposure form it reads
"an unmeasured common cause of later treatment and the control, or feedback that the declaration
excludes".

### 5.8 Simulated common cause

Unchanged in reading: descriptive movement under a declared latent law, with no verdict. Part F
adds X47's seven point laws, X48's longitudinal time-fixed latent, and X66 (M4):

| X66 part | request | in X82 |
| --- | --- | --- |
| (a) | MSM with another link | yes |
| (b) | another regime class with a known rule | yes |
| (c) | a fixed regime or MSM beside another axis | when X57 lands; the joint fit does not exist before then |
| (d) | risk-ratio tilt | yes, with the declared reading |
| (e) | binary replay under another method | yes, with a zero-strength reproduction witness per estimator |
| (f) | continuous replay under another method | `TMLE` variants yes. `DRTMLE` and `CTMLE` continuous fits need F5, a future-theory row, so no such fit exists |
| (g) | fixed-policy replay under another method | yes for shipped methods; X50 and X51 hold the DR-TMLE and C-TMLE policies |
| (h) | PAR or PAF under `DRTMLE` or `CTMLE` | when X50 (c), X51 (a) and X62 (d) land |
| (i) | a parameter off the arm or policy axis | yes |

Nothing is excluded here. Parts (c), (f) and (h) wait for the fits they would assess. F13's parts
stay excluded (section 9).

### 5.9 E-value

The bounding factor is a theorem (Ding and VanderWeele 2016, Result 1; published, read), so the
point E-value is L1 on every fit it covers, under its stated conditions. The limit E-value reads
the interval, so it is L2 only on a configuration with registered coverage evidence and no
linear-remainder exposure (5.13). Elsewhere the limit prints with "the interval's coverage is not
established for this fit".

| request | calculation | status |
| --- | --- | --- |
| CDE risk ratio (X49) | per-arm bounding factor (X49 contract) | include |
| standardized E-value with a response mechanism (X65 a) | plug-in population SD | include |
| stratum-conditional (X65 b) | finite partition | include |
| derived RR for C-TMLE, DR-TMLE, after fold evaluation, CDE (X65 c to e) | same-seed equality witnesses | include |
| point-treatment survival or cumulative incidence risk ratio at a horizon (`TimeToEvent`) | `1(T <= t)` is a binary outcome. The bound needs `U` to confound treatment and event only, with censoring at random given `(A, W)`. The same holds for a cause-specific cumulative incidence. The report declares it | include; the limit needs registered survival risk-ratio coverage |
| ATT, ATC on a binomial outcome (F34) | not covered by Result 1 as read | excluded: calculation unknown until R7 |
| regime, policy or incremental contrast; any longitudinal regimen contrast (F34, F16 c) | R3: no published longitudinal E-value; with feedback a regime contrast is a g-formula quantity, and Result 1 does not carry over | excluded: calculation unknown (R3 confirmed) |
| learned-rule contrast (F27) | data-adaptive target | excluded: calculation unknown |

### 5.10 Omitted-variable bound

| request | calculation | status |
| --- | --- | --- |
| regime, shift and MSM axes; a response mechanism; an intermediate (X9) | each is a linear functional of one outcome regression with a Riesz representer (X9 contract) | include |
| DR-TMLE (X50 e) and C-TMLE (X51 f) | the bound from a full-covariate representer under a declared consistent mechanism. `sigma^2 = E(Y - Qbar)^2` is at least its true value under a wrong `Qbar`, so the point bound is conservative. Recentring on the fit's point needs the fit's own DR condition, a separate assumption. The report names both | include the point bound, descriptive (D⁶). No limit claim: DR-TMLE is linear-remainder-exposed (5.13) |
| repeats above 1 (X65 f) | per-draw bound, median | include |
| benchmark dropping every covariate (X65 g) | intercept-only short model, after X63 (c) | include when X63 (c) lands |
| incremental (`ipsi`) axis | the mechanism is part of the estimand | excluded: calculation unknown |
| any longitudinal fit (F16 c) | R3: the published OVB covers a linear functional of one long regression whose score reads only short variables; time-varying confounding that affects later covariates breaks that (R3 derivation) | excluded: calculation unknown (R3 confirmed) |

### 5.11 Missingness tilt and tipping gamma

X65 (h) and (i) add the natural-course mean, ratios, regime means and MSM coefficients. The
longitudinal censoring tilt stays excluded: R3 found nothing published for LTMLE or confounded
regimes.

### 5.12 Marginal sensitivity model bounds (Part H)

Tan (2006, *JASA* 101(476), Section 4.2, eq. (9); published, read) defines the model. R4 compared
three estimators. Zhao, Small and Bhattacharya (2019) is valid but not sharp. Dorn and Guo (2023)
is sharp for continuous `Y` only. Dorn, Guo and Kallus (2025, *JASA* 120(549)), Theorem 1, gives
doubly sharp and doubly valid ATE bounds. All three were read only as preprints, so none is
citable yet.

Part H implements the Dorn, Guo and Kallus estimator for the point-treatment ATE. Arm-mean bounds
are the components of the ATE bound (upper ATE = upper `E[Y^1]` minus lower `E[Y^0]`), a
standard step. Before Part H's docs cite anything, the published DOI version is read
(R8). R8 confirms the theorem numbering and whether its conditions admit a binary outcome. If they
do not, the binary-outcome bound is excluded with that reason. The authors' code is the comparator
(section 11). The longitudinal analogue stays excluded: Tan (2025, *Biometrika* 112(1); AM, read)
gives population bounds only and leaves sample estimation to future work (Sections 3.2 and 6.3).

### 5.13 Linear-remainder exposure of each reading (M3)

`LINEAR-REMAINDER-AUDIT.md` gives the exposure of each shipped interval. A reading that uses the
fit's SE or interval inherits it. The placebo t rule uses no SE. On the placebo law `g_0` is
constant. A GLM or booster `g_n` fitted to a permuted `A'` has an error that is mean-zero over
permutations. So the DR-TMLE linear term, which is linear in `g_n - g_0`
(`LINEAR-REMAINDER-AUDIT.md:49`), adds permutation variance and no conditional bias. The SE-free
`t` absorbs that variance. The placebo therefore cannot see the linear term, and its verdict does
not depend on seeing it (n1). A cell that must show the term would use a systematically offset `g`
learner, like the audit's `pislow` (`:112`). No short study needs one.

| family | exposure (audit) | subset, negative control, E-value / OVB / tilt limit | placebo | short-study cell (8.5) |
| --- | --- | --- | --- | --- |
| TMLE (every shipped axis), CV-TMLE, MTP, IPSI point, learned rule | no: product remainder | V within scope | V within scope | T1, T2 (GLM, ATE); T3 (booster, ATE, placebo only). Other axes: none |
| C-TMLE per-arm `oat` (admitted by `per_arm_parametric_support`) | handled by the stacked parametric curve (X58 evidence: SE ratio 0.98 to 1.01) | V within scope | V | none |
| C-TMLE shared `oat` | yes (condition (v), `R24`); no interval (`generated_design_plugin`) | D | V (SE-free) | none |
| C-TMLE selector paths | unclear; no interval (`working_mechanism_plugin`) | D | V (SE-free) | C1 (greedy, placebo) |
| DR-TMLE with a known complete-data mechanism | no: H2, `R_3 ≡ 0` | V within scope | V | D1 |
| DR-TMLE with an estimated mechanism (all guards, MAR, composite) | yes: `R_3`, `R̃_5`, eq. (21) | D | V within scope | D2 (placebo) |
| LTMLE, SDR, IPSI, survival, competing | no: sums of products | V within scope | V within scope | L1 (LTMLE survival), S1, I1 |
| `SequentialGComputation`, `SequentialIPW` with every regression a GLM | no | V within scope | V | B1, B2 |
| the same with a data-adaptive regression (`adaptive_baseline_plugin`, F35) | no interval | D | V (SE-free) | none |
| `ParametricGFormula` | no: second order in `theta_n - theta` (X45) | V within scope | V | B3 |
| `StructuralNestedMean`, cross-fitted, or in sample with every learner a `GLM` | no: a sum of products of nuisance errors (audit row, Part D) | V within scope | V within scope | follow-up SD (8.5) |
| `StructuralNestedMean`, in sample with another learner (`adaptive_baseline_plugin`) | no interval | D | V within scope | none |
| `AdaptiveIPTW` (X21) | yes (WP302) | V only where X21 ships an interval (H1, H2 or a known mechanism); else D | V within scope | follow-up SI (8.5) |

"none" means the theory allows the verdict but no short-study cell covers it. The rule prints
descriptively there until someone requests a cell (8.8).

The plasmode and held-design generated-outcome reports measure coverage; they do not rely on it.
On DR-TMLE they can see the linear term only on a generated law that is non-H1 with an estimated
index. Part E's DR-TMLE witness uses such a law.

## 6. The target coverage after X82

Rows are instruments; columns are families. `V` = the theory supports a verdict (L2 or L3). The
verdict is live only for fits inside the scope of a passing registry row (4.1); outside it the same
cell is descriptive. `D` = runs, descriptive (L0 or L1). `X` = excluded, with the reason in
section 9. `-` = not applicable.

When each `V` goes live (rev 3):

| kind of `V` | live from | scope |
| --- | --- | --- |
| generated outcome (held design) and plasmode readings | the merge of the part that ships them (A, E) | the generated law, `R ≥ 400`, the bands of 4.2.1 |
| placebo, subset, negative control | the merge of the short-study follow-up PR that registers the family's cell (8.5) | the cell's law, `n`, learner and data-shape bounds (4.1) |
| a `V` with no short-study cell (for example TMLE on the ATT axis, C-TMLE per-arm `oat`, an LTMLE booster) | the merge of a requested cell | descriptive until then (8.8) |

| instrument | TMLE | C-TMLE | DR-TMLE | LTMLE end-of-study, repeated, MSM | LTMLE survival, competing | SDR | IPSI | g-comp / g-formula | seq. IPW | SNMM | AdaptiveIPTW |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| placebo (permute or draw) | V¹ | V | V | V¹ | V | V | V | V | V | V | V (Part I) |
| random common cause, paired shift | D | D | D | D | D | D | D | D | D | D | D |
| random common cause, noise-column generated report | V² | V² | V² | V² | V² | V² | V² | V² | V² | V² | V² |
| subset | V | V/D³ | V/D⁴ | V | V | V | V | V/D⁵ | V/D⁵ | V/D⁶ | V/D⁷ |
| bootstrap stability | D | D | D | D | D | D | D | D | D | D | D |
| bootstrap measurement error | D | D | D | D | D | D | D | D | D | D | D |
| generated outcome, held design: bias | V | V | V | V (static) | V (static, recoded exit) | V (static) | V (noise only) | V (static) | V (static) | V | V |
| generated outcome, held design: SE ratio and coverage | V/D⁸ | V/D⁸ ¹⁵ | V/D⁸ | V/D⁸ | D⁸ | V/D⁸ | D⁸ | V/D⁸ ¹⁵ | V/D⁸ ¹⁵ | V/D⁸ | V/D⁸ |
| plasmode, any policy: bias, SE ratio, coverage | V | V¹⁵ | V | V | V | V | V | V¹⁵ | V¹⁵ | V | V |
| negative-control outcome (incl. pre-treatment) | V⁹ | V⁹/D³ | V⁹/D⁴ | V⁹ | V⁹ | V⁹ | V⁹ | V⁹/D⁵ | V⁹/D⁵ | V⁹/D⁶ | V⁹/D⁷ |
| future-treatment negative-control exposure | - | - | - | V⁹ ¹⁰ (`Y_t` on repeated, else `L_{t+1}`) | V⁹ ¹⁰ (`L_{t+1}` only) | V⁹ ¹⁰ | V⁹ ¹⁰ | V⁹ ¹⁰ | V⁹ ¹⁰ | V⁹ ¹⁰ | - |
| simulated common cause | D (X47, X66) | D (X66 e, h) | D (X66 e, g, h) | D (X48 scope); X (F13 rest) | X (F13) | D (X48 scope) | X (F13) | D (X48 scope) | D (X48 scope) | X (F13) | D (point scope) |
| E-value | D/V¹¹ | D/V¹¹ (per-arm `oat`) | D¹² | X (R3); D/V¹¹ for `TimeToEvent` | X (R3) | X | X | X | X | X | D/V¹¹ |
| omitted-variable bound | V¹³ | D¹⁴ | D¹⁴ | X (R3) | X (R3) | X | X | X | X | X | X |
| missingness tilt | D/V¹¹ | D/V¹¹ | D¹² | X (R3) | X (R3) | X | X | X | X | - | X |
| marginal sensitivity model bounds | V¹³ (Part H, ATE; arm means) | X | X | X (R3) | X (R3) | X | X | X | X | X | X |

1. The MSM column: V for tensor designs with product weights; otherwise the computed null prints
   as L1, descriptive (5.1.4). The learned-rule contrasts are V (5.1.1).
2. Bias always; SE ratio and coverage through the plasmode form (5.2, 5.6).
3. V for per-arm `oat` admitted by `per_arm_parametric_support`; D for shared `oat` and selector
   paths, which report no interval (5.13).
4. V with a known complete-data mechanism (H2); D with an estimated mechanism (linear remainder,
   5.13).
5. V when every regression is a GLM, and for `ParametricGFormula`; D with a data-adaptive
   regression (F35, no interval).
6. V within scope: the Part D audit row reads "no" (a sum of products of nuisance errors). D for an
   in-sample fit with a learner other than `GLM`, which reports no interval. Every SNMM reading
   prints descriptively until SD registers SN1.
7. V only where X21 ships an interval; else D.
8. V only where the covariate part of the target's influence curve is identically 0 on the
   generated law (5.5.1). Elsewhere D, and the report points to the plasmode.
9. L3 needs the declared negative-control assumptions. Without them the reading stops at L2.
10. Under the declared no-feedback design (5.7.2). The control is `Y_t` only on a repeated-outcome
    panel, and a declared `L_{t+1}` elsewhere (N2). The construction is refused when the control
    is constant on the analysis set, when `T = 1`, or when a non-repeated panel has no
    time-varying covariate. It is fitted as a point-treatment fit, so the point TMLE cell of the
    control's outcome family applies (T1 or T2).
11. The point reading is L1. The limit reading is L2 where the configuration has registered
    coverage and no exposure.
12. The point reading is L1. The limit is D (linear remainder, 5.13), except with a known
    mechanism.
13. Within the scope of its registered coverage study; outside it, D.
14. The point bound under the declared consistent-mechanism assumption; no limit claim.
15. Bias only where the fit reports no interval: C-TMLE shared `oat` and selector paths, and the
    F35 baselines with a data-adaptive regression (5.13, `ctmle.py:698-732`). SE ratio and
    coverage do not exist there (n5).

Excluded on cost: no instrument. Section 8.7 lists the configurations whose verdict calibration
costs too much, which stay descriptive. Section 8.8 lists the configurations that the short
studies leave descriptive by design.

## 7. Parts, order and PRs

Eric, 2026-10-22 00:26Z: no part waits on a study. Two kinds of PR follow from that.

| kind | merges when | verdicts it ships |
| --- | --- | --- |
| code part (A, C to I) | its unit tests, witnesses and mutation controls pass in the fast suite, CI is green, and its Opus medium implementation review is remediated | descriptive by default, as the ladder requires (section 1). The exception is the exact-reference readings of 4.2.1, which need no study |
| short-study follow-up (SP, SL, SD, SI, SG, SH) | its declaration has a design test and a short design review, its run is committed, and the fast tier recomputes its verdicts | the registry rows its passing cells license. A failed cell keeps its rule descriptive and goes to diagnosis; it does not block anything |

For X82 this replaces the AGENT-BRIEF "Python studies gate" rule: a part never waits for its
study. Each code part's docs label a study-backed rule "descriptive until its calibration study
lands", and the follow-up PR edits that label.

### 7.1 Code parts

| part | content | depends on | absorbs |
| --- | --- | --- | --- |
| A | the default refit cap and its test (Rev 4), the evidence ladder, registry with calibration scopes (data-shape axes, resolved learner parameters), tri-state verdicts, replaced statistics (t placebo with its degenerate cases, subset reference and fold slice, paired shift, bootstrap fold rule), the placebo with a known mechanism (n2), the MSM tensor placebo (5.1.4) and the learned-rule placebo (5.1.1) (n3), held-design generated-outcome readings with the covariate-part check, point plasmode, the equivalence bands and the `R = 400` design test (4.2.1), scope-containment and empty-registry tests, docs audit | - | - |
| C | longitudinal refute adapter: Markov placebo (5.1.2), random common cause (baseline and per node), subset, bootstrap stability, held-history generated outcomes with recoded exit (5.5.2), negative-control outcome, pre-treatment control, future-treatment exposure with the N2 control and refusal (5.7.2); for LTMLE, SDR, IPSI, g-comp, IPW, g-formula, survival, competing, repeated, MSM | A | X67 (a) |
| D | SNMM: `assessment_family`, one declaration per operation, the refute adapter (blip nulls), the linear-remainder audit row | A, C | X74 (a) |
| E | generated processes: point families beyond Gaussian ATE (binomial, other arms, ratios, CDE, MSM, interventions, missing outcomes) and the longitudinal plasmode, all judged by the bands of 4.2.1; witnesses, including a DR-TMLE non-H1 estimated-index generated law | A, C | X67 (b) to (e) |
| F | simulated common cause: X47 point laws, X48 longitudinal time-fixed latent, X66 parts (a), (b), (d), (e), (g), (i) and the shipped part of (f); frozen-rule replay for learned rules (subset, random common cause, generated outcomes). No study reads the replay (n3) | A | X47, X48, X66, X11 (o) |
| G | E-value and omitted-variable bound coverage of 5.9 and 5.10; missingness tilt X65 (h), (i). New limit claims print descriptively until SG lands | A | X9, X49, X50 (e), X51 (f), X65 |
| H | marginal sensitivity model bounds, point-treatment ATE and arm means (Dorn, Guo and Kallus). The interval prints descriptively until SH lands | A; R8 read before docs cite it | new |
| I | AdaptiveIPTW: every applicable instrument | X21 merged; A, C | - |

Rev 2's Part B held only a study. It is now the follow-up SP.

### 7.2 Short-study follow-up PRs

| PR | study | after | cells (8.5) | registry rows it adds |
| --- | --- | --- | --- | --- |
| SP | `refuter-calibration-point` | A merged | T1, T2, T3, C1, D1, D2 | point placebo, subset and negative control within each cell's scope; the future-treatment exposure through T1 and T2 |

SP note (2026-10-22, cleverly-tmle #431): the declared SP study ran no future-treatment reading, so the point future-treatment exposure stays descriptive. A later study must add it.
| SL | `refuter-calibration-longitudinal` | C merged | L1, S1, I1, B1, B2, B3 | longitudinal placebo, subset and negative control within each cell's scope |
| SD | one SNMM cell in `refuter-calibration-longitudinal` | D merged | SN1 (placebo; subset and negative control after the audit row) | SNMM rows |
| SI | one AdaptiveIPTW cell in `refuter-calibration-point` | I merged | AI1 (placebo; subset and negative control where X21 ships an interval) | AdaptiveIPTW rows |
| SG | coverage cells for each new limit claim of Part G | G merged | one 200-trial coverage cell per new interval claim | E-value, OVB and tilt limit rows |
| SH | a coverage cell for the bound's interval | H merged | one 200-trial coverage cell | the Γ-bound interval row |

Each follow-up is its own declaration with its own design test (8.2). Its run goes to one Sonnet
runner thread (cloud, Python only), in checkpointed chunks, per Eric's study-runner rule.

### 7.3 Order

A first. Then C, F and G in parallel. D and E after C. H after R8. I after X21. Each follow-up PR
opens as soon as its part merges, and it never holds up a later part.

Every part blocks the beta (Eric, 2026-10-21 23:42Z), so X68 and X69 wait for all of them. The
follow-ups are part of the row and also land before the beta. They cost about 15 CPU-hours in
total, so they do not set the schedule. A red cell does not block the beta: its rule stays
descriptive, and the diagnosis gets an owner. X66 parts (c) and (h) follow X57, X50 (c), X51 (a)
and X62 (d). Those rows are after beta, and the fits these parts would assess do not exist until
they land.

Roadmap edit (in Part A's PR): add X82 with parts A, C to I and the follow-ups; remove the absorbed
parts from X9, X11, X47, X48, X49, X50, X51, X65, X66, X67 and X74. In the same commit, repoint
every refusal constant whose `roadmap=` names an absorbed row to `X82` (CLAUDE.md: no stale
owners). Add R7's question to F34, and add the longitudinal censoring tilt to F16.

## 8. Studies

Rev 3 replaces rev 2's sizing (M1) and budget (M7) with short studies (Eric, 2026-10-22 00:26Z).
They follow the review's "Minimal check per verdict rule" section.

### 8.1 What the short studies check

A verdict is a decision rule. Its size and power depend on the method, the learner, the law and
`n`, through finite-sample departures that theory does not pin: the placebo's conditional bias and
normality (5.1.3), the subset remainder (5.3), and the coverage of the fit's interval on a control
law (5.7). Each short study checks one thing per rule: that the rule is not grossly miscalibrated
on one covered configuration. It does not certify size to ±0.02. The generated-outcome and plasmode
readings need no study, because their reference is exact and the Part A design test fixes their
bands (4.2.1).

| verdict rule | what licenses it | short-study evidence |
| --- | --- | --- |
| placebo `t` (5.1.3) | its size on the covered configuration, and its power against a stale-row defect | one size cell and one power cell per configuration |
| subset `rho` (5.3) | the size of the two-tailed chi-square rule, and its power against a halved and a doubled SE | the same size trials; power read on them by rescaling (8.2) |
| negative-control `z` (5.7) | the coverage of the fit's interval on a valid control law, and its power against a confounded control | one control fit per size trial; one confounded-control fit per power trial |
| future-treatment and pre-treatment controls | the point TMLE negative-control cell of the control's family, and their nonzero witnesses | no extra cell (5.7.2) |
| MSM tensor placebo, learned-rule placebo | the exact null (fast-suite enumeration), and the `t` size of the TMLE GLM cell | no extra cell. The scope sentence names the TMLE GLM cell, and the fit must match it on every other axis |
| generated outcome, plasmode | the exact reference and the bands | no study (4.2.1) |

### 8.2 Design (fixed in each follow-up's declaration, then design-reviewed before queuing)

| element | rule |
| --- | --- |
| laws | each cell uses its family's registered primary-study law where one exists, so the evidence pages already describe it. Point cells pad the baseline covariates to 20 with declared weak confounders. Then the covariate-count bound (20 / 2,000 = 0.01) covers common fits (N4). Binary outcomes use a prevalence near 0.10. Each law adds a declared valid negative-control outcome (shared measured confounding, no treatment effect, the cell's outcome family) and a confounded control for the power cell (an unmeasured `U` that drives the treatment and this control only, never `Y`) |
| configurations | the cells of 8.5. Each cell records its configuration in `cells.csv` from the fitted result (4.1 item 6) |
| readings | per cell: placebo `t`; subset `rho`, both tails; negative-control `z`. A reading applies only where 5.13 allows it |
| size cell | 200 trials. A reading passes when it rejects in at most 17 trials (8.5%) |
| power cell | 50 trials. A reading passes when it detects the defect in at least 38 trials (76%). Each defect is sized so that the per-trial power is at least 0.95 |
| placebo power | a stale-row mutation: a declared share `q` of rows keeps its treatment. `q` is chosen so the computed conditional shift is at least 0.850 permutation SD, which gives power 0.95 at `R = 20` (`m1.out`). The design test computes it from the declared law, the efficiency SD and `n` (AGENT-BRIEF "Power-cell sizing"). 20 refits per trial; the original fit is shared with size trials 1 to 50 |
| subset power | source mutations that halve and double the reported SE (per-trial power 0.984 and 0.988, `m1.out`). `rho` is linear in `1/SE`, so the study applies each mutation to the recorded `rho` of size trials 1 to 50. That is exact and costs no fits |
| negative-control power | the confounded control, with `U` strength set so its bias is at least 3.605 control SE (power 0.95, `m1.out`). One fit per trial, on size trials 1 to 50 |
| multiplicity (n6) | none. Each follow-up PR is its own declaration. A failed reading keeps its rule descriptive; it licenses nothing |
| lower limit (m11) | each size reading also reports its rejection count's lower Clopper-Pearson limit. A conservative reading does not gate. Its power cell decides whether the rule detects its defect |
| refits per trial | `R = 20` for placebo and subset, the default (Rev 5); one negative-control fit |
| controls | every power cell is the control of its size cell: the mutation must fail the rule |
| red reading | declared before each run, per AGENT-BRIEF "Reading a red calibration row" and the red-cell rule. A size red is a defect suspect until diagnosed. A red with no defect goes to reporting with an owner, and its registry row stays descriptive. No rerun buys a pass |

### 8.3 Pass thresholds and their operating characteristics

Commands (exit 0 each). The first is the review's script; the second is this revision's. Both go
to `reviews/x82/rev3/` in this revision's commit (z3).

```text
/home/user/cleverly-tmle/.venv/bin/python -I /tmp/claude-0/x82-review2/minimal.py
/home/user/cleverly-tmle/.venv/bin/python -I /tmp/claude-0/x82-rev3/study_min.py
```

Output of `minimal.py` (pass thresholds only):

```text
size cell N=200, pass if rejections <= 17: P(pass|0.05)=0.9879 P(pass|0.10)=0.2849 P(pass|0.15)=0.00432
size cell N=300, pass if rejections <= 25: P(pass|0.05)=0.9950 P(pass|0.10)=0.1949 P(pass|0.15)=0.00038
power cell N=50, pass if detections >= 38: P(pass|0.95)=1.0000 P(pass|0.80)=0.8139 P(pass|0.50)=1.53e-04
power cell N=40, pass if detections >= 30: P(pass|0.95)=1.0000 P(pass|0.80)=0.8392 P(pass|0.50)=1.11e-03
```

Output of `study_min.py` (thresholds):

```text
size cell N=200, pass if rejections <= 17:
  true size 0.05: P(pass) = 0.9879
  true size 0.06: P(pass) = 0.9429
  true size 0.08: P(pass) = 0.6634
  true size 0.10: P(pass) = 0.2849
  true size 0.15: P(pass) = 0.0043
power cell N=50, pass if detections >= 38:
  true power 0.95: P(pass) = 1
  true power 0.90: P(pass) = 0.999
  true power 0.80: P(pass) = 0.8139
  true power 0.70: P(pass) = 0.2229
  true power 0.50: P(pass) = 0.0001529
coverage cell N=200, pass if covers >= 180 (Parts G, H):
  true coverage 0.95: P(pass) = 0.9988
  true coverage 0.93: P(pass) = 0.9582
  true coverage 0.90: P(pass) = 0.5592
  true coverage 0.85: P(pass) = 0.0255
```

| cell | trials | passes when | P(pass) |
| --- | --- | --- | --- |
| size | 200 | rejections ≤ 17 | 0.988 at true size 0.05; 0.943 at 0.06; 0.663 at 0.08; 0.285 at 0.10; 0.004 at 0.15 |
| power | 50 | detections ≥ 38 | 1.000 at true power 0.95; 0.999 at 0.90; 0.814 at 0.80; 0.223 at 0.70; 1.5e-4 at 0.50 |
| coverage (SG, SH) | 200 | covers ≥ 180 | 0.999 at true coverage 0.95; 0.958 at 0.93; 0.559 at 0.90; 0.026 at 0.85 |

The 300-trial size cell is not used. It lowers the pass probability at true size 0.10 only from
0.28 to 0.19, at 1.5 times the cost.

### 8.4 Plan checks

| script | where | what it checks | output |
| --- | --- | --- | --- |
| `m2.py` | `reviews/x82/rev2/` | size of the SE-free placebo t rule (5.1.3) | the table in 5.1.3 |
| `b1.py` | `reviews/x82/rev2/` | exact longitudinal placebo null (5.1.2) | `placebo (independent Markov): risk(always)=0.497468068021 risk(never)=0.497468068021 risk(1,0)=0.497468068021 contrast=+0.000e+00`; `mutant (A1 law depends on follow-up pattern): ... contrast=+3.836e-01` |
| `b2.py` | `reviews/x82/rev2/` | held design against resampled-`W` plasmode (5.5.1, 5.6) | `held: bias -0.00025 (MC SE 0.00079); SD 0.05000; mean SE 0.05949; SE ratio 1.190; coverage 0.9782`; `plasmode: bias +0.00115 (MC SE 0.00098); SD 0.06168; mean SE 0.05993; SE ratio 0.972; coverage 0.9457`; `held-design prediction ... = 1.182` |
| `m1.py` | `reviews/x82/rev2/` | placebo, subset and negative-control per-trial power | quoted in 8.2 |
| `b2ci.py` | `/tmp/claude-0/x82-review2/` (review) | the plasmode SE-ratio interval (N1) | `plasmode: SE ratio 0.9714, 95% delta interval [0.9495, 0.9938], contains 1: False` |
| `n1_bands.py` | `/tmp/claude-0/x82-rev3/` | the equivalence bands and the default `R` (4.2.1) | quoted in 4.2.1 |
| `study_min.py` | `/tmp/claude-0/x82-rev3/` | thresholds (8.3) and budget (8.6) | quoted in 8.3 and 8.6 |

These are plan evidence. Part A turns `b1.py`, the `b2.py` prediction and `n1_bands.py` into fast
tests.

### 8.5 Cells

Point cells use `n` = 2,000 and 5-fold cross-fitting. Longitudinal cells use `n` = 1,000 and `T` =
2, with the fold count declared explicitly (LTMLE defaults to `n_folds=10`,
`longitudinal/estimator.py:4671`; n9). Every cell has a power cell of the same configuration (N3).

| cell | follow-up | configuration | outcome | size readings | power readings |
| --- | --- | --- | --- | --- | --- |
| T1 | SP | TMLE ATE, GLM nuisances | Gaussian | placebo, subset, negative control | placebo, subset (×0.5, ×2), negative control |
| T2 | SP | TMLE ATE, GLM nuisances | binary | placebo, subset, negative control | the same |
| T3 | SP | TMLE ATE, shallow booster (`HistGradientBoosting`, depth 2, 100 iterations, resolved early stopping recorded) | binary | placebo | placebo |
| C1 | SP | C-TMLE greedy, GLM | binary | placebo | placebo |
| D1 | SP | DR-TMLE, known complete-data mechanism (H2), GLM | binary | placebo, subset, negative control | the same as T1 |
| D2 | SP | DR-TMLE, estimated `g`, GLM | binary | placebo | placebo |
| L1 | SL | LTMLE static regimens, GLM | survival | placebo, subset (no negative control: see below) | placebo, subset (×0.5, ×2) |
| S1 | SL | SDR, GLM | end-of-study | placebo, subset, negative control | the same as T1 |
| I1 | SL | IPSI, GLM | end-of-study | placebo, subset, negative control | the same as T1 |
| B1, B2, B3 | SL | g-computation, sequential IPW, parametric g-formula; GLM | end-of-study | placebo, subset, negative control | the same as T1 |
| SN1 | SD | SNMM regimen contrast, GLM, five folds | law E of SL (SD declaration rev 2: the SNMM with intercept blips is correctly specified there) | placebo; subset and negative control after the audit row | the same readings |
| AI1 | SI | AdaptiveIPTW, a non-H1 law with an estimated index | binary | placebo; subset and negative control where X21 ships an interval | the same readings |

**L1 deviation (SL declaration, 2026-10-22).** The shipped Part C2 `refute` refuses a negative-control outcome on a survival fit, because no replacement keeps the risk sets (`_refuse_negative_control_design`). L1 therefore reads the placebo and the subset rule only, and no survival row of the negative-control rule exists. SL registers 17 rows, not 18.

That is 29 size readings in SP and SL. The DR-TMLE booster (rev 2 P12) is gone, so its reduced
outcome learner needs no declaration (n9).

**Scope sentence (N4).** Each registry row's sentence names the law, `n` and learner, and states
the check's resolution. For T1: "Calibrated against gross miscalibration on the `<primary study>`
law at `n` = 2,000 with 20 covariates, TMLE ATE, GLM nuisances, 5-fold cross-fitting. A rule with
true size 0.15 fails this check with probability above 0.99."

**Registry `theory` line.** "Checked against gross miscalibration only: 200 trials, pass at no
more than 17 rejections. True size 0.05 passes with probability 0.988, 0.08 with 0.663, 0.10 with
0.285, and 0.15 with 0.004."

### 8.6 Budget

Per-fit seconds come from the rev 2 timing probes (`reviews/x82/rev2/probe_time.out` to
`probe4.out`; one thread; median of 2 or 3 fits). Size cells: 42 fits per trial (original, 20
placebo, 20 subset, 1 control), or 21 for placebo-only cells. Power cells: 20 placebo refits and
one confounded-control fit per trial; subset power costs no fits (8.2). Output of `study_min.py`:

```text
size cells, 200 trials:
  T1 TMLE GLM cross-fit, Gaussian: 0.16 CPU-h
  T2 TMLE GLM cross-fit, binary: 0.16 CPU-h
  T3 TMLE booster cross-fit, binary: 5.37 CPU-h
  C1 C-TMLE greedy GLM: 1.17 CPU-h
  D1 DR-TMLE GLM, known mechanism: 1.17 CPU-h
  D2 DR-TMLE GLM, estimated g: 0.58 CPU-h
  L1 LTMLE GLM survival T=2: 1.17 CPU-h
  S1 SDR GLM: 0.93 CPU-h
  I1 IPSI GLM: 0.93 CPU-h
  B1 g-computation GLM: 0.23 CPU-h
  B2 sequential IPW GLM: 0.23 CPU-h
  B3 parametric g-formula GLM: 0.23 CPU-h
power cells, 50 trials:
  T1: placebo + negative control: 0.02 CPU-h
  T2: placebo + negative control: 0.02 CPU-h
  T3: placebo: 1.28 CPU-h
  C1: placebo: 0.28 CPU-h
  D1: placebo + negative control: 0.15 CPU-h
  D2: placebo: 0.14 CPU-h
  L1: placebo + negative control: 0.15 CPU-h
  S1: placebo + negative control: 0.12 CPU-h
  I1: placebo + negative control: 0.12 CPU-h
  B1: placebo + negative control: 0.03 CPU-h
  B2: placebo + negative control: 0.03 CPU-h
  B3: placebo + negative control: 0.03 CPU-h
size total 12.3, power total 2.3, all 14.7 CPU-h
left out: LTMLE booster (10.6 s) size + power = 27.8 CPU-h
```

| follow-up | CPU-hours |
| --- | --- |
| SP (T1 to T3, C1, D1, D2) | 10.5 |
| SL (L1, S1, I1, B1 to B3) | 4.2 |
| SD, SI | probed in their declarations; one GLM-rate cell costs under 1.5 |
| SG, SH | probed in their declarations; one 200-trial coverage cell at the TMLE GLM rate costs about 14 CPU-seconds |
| total | about 15 |

The rates assume 0.5 s per LTMLE fit, above the probed 0.23 to 0.24 s. The point cells pad the
covariates to 20, so each declaration re-probes its per-fit time. If a follow-up's estimate
exceeds twice its line here, the runner thread reports to the orchestrator before it runs. One
Sonnet runner thread on one 4-vCPU VM with 4 worker processes runs the whole budget in about 4
hours of wall time (Q6).

### 8.7 Calibrations excluded on cost

| configuration | cost of one placebo-only size cell | consequence |
| --- | --- | --- |
| the default learner library, point (30 to 120 s per fit) | 200 × 21 × 30 to 120 s = 35 to 140 CPU-hours | placebo, subset and negative control stay descriptive on default-library fits. The opt-in generated-outcome and plasmode readings give a verdict, at the user's cost of `R = 400` refits (Q5, Rev 4) |
| the default learner library, longitudinal (about 920 s per fit, `tests/canonical/sequential_baselines_study/README.md:35`) | about 1,073 CPU-hours | same |
| fits whose inference is the full-refit bootstrap (X39 BCa, `full_refit_bootstrap`) | one fit is about 500 refits, so one trial is about 21,000 refits | placebo and subset stay descriptive on those fits |
| `ParametricGFormula` above a declared Monte Carlo size | decided in SL's declaration from a timing probe | calibrate at a declared Monte Carlo size and state it in the scope |

### 8.8 What the short design gives up

| given up | consequence | how to get it back |
| --- | --- | --- |
| scope beyond the cell | each verdict covers only its cell's law, `n` bounds, learner and data-shape bounds (4.1). The scope sentence says so | a requested cell |
| the axis cells (rev 2 A1 to A18, L18 to L24): ATT, ATC, multi-arm, ratios, PAR, PAF, regimes, stochastic, MTP, incremental, non-placebo MSM readings, CDE, missing outcome or treatment, clusters, weights, strata, learned-rule subset, `TimeToEvent`, LTMLE dynamic, stochastic, MTP, clustered, known node mechanisms, `T = 5` | those rules stay descriptive | one requested cell costs one 200-trial size cell and one power cell: under 1 CPU-hour at GLM rates |
| learner cells: the LTMLE booster (27.8 CPU-hours), a DR-TMLE booster, C-TMLE per-arm `oat` | booster LTMLE, booster DR-TMLE and per-arm `oat` fits stay descriptive | a requested cell (Q8 answered no for the LTMLE booster) |
| size resolution | a rule with true size 0.08 passes with probability 0.66, and one with true size 0.10 with probability 0.28. Only a rule with true size near 0.15 or above fails almost surely (0.996). The registry `theory` line states these numbers (8.5) | a larger cell for a rule that a user relies on |
| power resolution | a rule with per-trial power 0.80 passes with probability 0.81, and one with 0.70 with probability 0.22 | as above |
| no study-wide error bound | 30 size readings with true size 0.05 all pass with probability 0.9879^30 = 0.694. So about one run in three sends a correct rule to diagnosis. That costs a diagnosis, not a wrong verdict: the red rule stays descriptive | none in this design. The red-cell rule forbids a rerun that buys a pass. A later revision may declare a larger cell before it runs |
| booster-specific defect power | T3 measures placebo power on the booster cell only. Subset and negative-control verdicts are not licensed for the booster | a requested cell |

## 9. Exclusions (calculation unknown)

| instrument and fit | missing calculation | owner after X82 | research |
| --- | --- | --- | --- |
| E-value of an ATT or ATC on a binomial outcome | a bound for the causal RR among the treated or untreated | F34 | R7 |
| E-value of a regime, policy or incremental contrast, point or longitudinal | R3: no published longitudinal E-value; Result 1 does not carry over under feedback | F34, F16 (c) | R3 answered |
| omitted-variable bound on a longitudinal fit | R3: the published bound needs a score that reads only short variables | F16 (c) | R3 answered |
| sample longitudinal sensitivity bounds and their intervals | R3: Tan (2025) gives population bounds and leaves estimation open; nothing published gives an estimator with valid intervals | F16 (a), (b) | R3 answered |
| simulated common cause with censoring, post-treatment covariates, treatment-reading later nodes, time-varying latents | the identification arguments F13 lists | F13 | - |
| simulated common cause and E-value with missing outcomes or an intermediate beyond X47 | F12, F15 | F12, F15 | - |
| anything on a learned-rule value except the placebo and the frozen-rule replay | the target is data-adaptive | F27 | - |
| omitted-variable bound on the `ipsi` axis | the mechanism is part of the estimand | stays refused | - |
| longitudinal censoring tilt | R3: nothing published for LTMLE or confounded regimes | F16 (added in Part A) | R3 answered |
| a placebo verdict for a non-tensor MSM | the joint law of the permutation centre and the null estimate | the computed null prints (5.1.4) | - |
| Rosenbaum bounds, graph refuter | matched designs; a DAG object (Eric, Q3) | not filed | - |

## 10. Research

### 10.1 Answers received (`X82-sources.md`, plans main 7ffd0d8)

| id | question | answer used here | citable as read |
| --- | --- | --- | --- |
| R1 | permutation law of a studentized asymptotically linear statistic | no theorem for a refitted AIPW, TMLE or DML; the permutation null is `A ⟂ (W, Y)`. The placebo uses the SE-free t rule and simulation calibration (5.1.3) | Chung and Romano (2013), published |
| R2 | bootstrap of cross-fitted TMLE or DML | no published result; supported designs keep copies in one fold, freeze nuisances, or subsample. The bootstrap stays descriptive with copies in one fold (5.4) | none needed |
| R3 | longitudinal sensitivity | every longitudinal exclusion confirmed as calculation unknown (5.9 to 5.12, 9) | Ding and VanderWeele (2016), published; Tan (2025), AM |
| R4 | marginal sensitivity model | Part H on Dorn, Guo and Kallus Theorem 1; uncitable until R8 (5.12) | Tan (2006), published |
| R5 | plasmode precedents | none generates a time-varying history; the plasmode rests on the g-formula of the generated law alone (5.6) | Franklin et al. (2014), AM |
| R6 | DoWhy significance tests | supports not adopting `test_significance` (3.1) | code locators |

### 10.2 Open items (for the local research session, never for Eric)

| id | question | candidate sources | blocks |
| --- | --- | --- | --- |
| R7 | a bounding factor for the causal RR among the treated or the untreated (ATT, ATC E-value) | Ding and VanderWeele (2016), the published eAppendix | the F34 exclusion only |
| R8 | the published DOI version of Dorn, Guo and Kallus (2025, *JASA* 120(549)): theorem numbering, conditions, binary outcomes | doi:10.1080/01621459.2024.2335588 | Part H docs |

## 11. Comparators per part

| part | comparator | kind | blocks? |
| --- | --- | --- | --- |
| A, C | DoWhy 2116d5c perturbation constructions: permute, noise column, subset draw, bootstrap draw, dummy outcome | matching implementation of the perturbation only. The `draw` placebo and the longitudinal Markov placebo are deliberate departures | no |
| G | R `EValue` (version pinned at Part G) | matching implementation of the conversions | no |
| H | `CausalML/DoublyValidDoublySharpSensitivity` (commit pinned at Part H) | matching implementation of the bounds | no |

## 12. Questions for Eric

Answered 2026-10-21 23:42Z: "this blocks beta and should be prioritized; agree with all the calls
you made". Scale-down 2026-10-22 00:26Z: "dont gate this work behind studies [...] design short
studies that check whats necessary only". Q5 and Q6 are settled by the scale-down. Refit cap
2026-10-22 01:02Z: "fake outcome check just should not run as a default option; any checks that
requires over 5 refits should be opt in. Q8 is no". That answers Q7 and Q8 (Rev 4).

| id | question | answer or default |
| --- | --- | --- |
| Q1 | Does this row block the beta? | answered: the whole row blocks the beta and is prioritized. The short-study follow-ups are part of the row; a red cell does not block the beta (7.3) |
| Q2 | Do today's refute verdicts go descriptive now? | answered: yes, in Part A. Verdicts return per configuration as each short-study follow-up lands |
| Q3 | Which instruments beyond DoWhy? | answered: add Γ bounds (H), pre-treatment negative controls (C), plasmode (E); exclude the graph refuter and Rosenbaum bounds; OverRule after beta |
| Q4 | Fold the known-calculation parts of X9, X11 (o), X47, X48, X49, X50 (e), X51 (f), X65, X67, X74 (a) into X82? | answered: yes. Rev 2 adds X66 under the same rule |
| Q5 | Do default-library fits get placebo, subset or negative-control verdicts? | settled by the scale-down: no. One placebo-only cell costs 35 to 140 CPU-hours (point) or about 1,073 (longitudinal), so no cheap cell exists (8.7). Those fits get the descriptive statistics, and the generated-outcome and plasmode readings, which need no study |
| Q6 | How many runner VMs? | moot: the short studies cost about 15 CPU-hours. One runner thread on one 4-vCPU VM runs them in about 4 hours of wall time (8.6) |
| Q7 | The generated-outcome and plasmode readings need `R = 400` refits for a verdict (today's default is 100). Accept the larger default? | answered 2026-10-22 01:02Z: the generated-outcome check does not run by default, and every check above 5 refits is opt-in (Rev 4); the cap is 20 since 01:51Z (Rev 5). When requested, `R` defaults to 400. Rev 3 default was: accept. `R = 400` is the smallest value at which a calibrated fit passes with probability at least 0.90 (0.931; 4.2.1). A user may pass a smaller `R` and get the readings at L1. A default-library point fit then costs 3.3 to 13 hours per report |
| Q8 | Add the LTMLE booster cell (27.8 CPU-hours, about 1.9 times the rest)? | answered 2026-10-22 01:02Z: no. Booster LTMLE fits stay descriptive until a user needs the verdict (8.8) |

## 13. Open questions for the plan review

### 13.1 Answered by the rev 1 and rev 2 reviews (adopted)

1. **`zbar` or the coverage share?** Neither. The placebo reads the SE-free t on the draws
   (5.1.3); the scale ratio prints beside it as a descriptive check.
2. **Both tails of `subset`?** Yes, at `alpha/2` each. Fold redraw is removed at the source
   (5.3, m12).
3. **`R = 20`?** Yes, as the default since Rev 5 (cap 20). History: Rev 4 set the cap at 5. The default is `R = 5`, which detects
   gross faults only (a 2.204 permutation SD placebo shift, an SE off by a factor of 5).
   `R = 20` is the opt-in stronger check, and both get registry rows.
4. **Pre-treatment control.** The adjustment exclusion is not enough. The residual-variance floor
   and the in-adjustment-set refusal are added (5.7.1, m6). The declaration adds "the control does
   not affect treatment given `W`" (n8).
5. **DR-TMLE and C-TMLE OVB.** Include the point bound as descriptive, naming both assumptions. No
   limit claim (5.10, 5.13).
6. **MSM placebo with modifiers.** The refusal is replaced: exact zero for tensor designs with
   product weights; the computed projection null elsewhere, without a verdict (5.1.4).
7. **An exact-null rule for the generated-outcome readings?** No. Equivalence bands with `R` sized
   for a 0.90 pass (4.2.1, N1).
8. **Bonferroni-sized cells?** No. Short cells that detect gross miscalibration, with no
   multiplicity correction (8, Eric's scale-down).
9. **Power per family group?** No. One power cell per size-cell configuration (8.5, N3).

### 13.2 For the rev 3 review

1. **Bands.** Are `|bias| ≤ 0.20 SD`, SE ratio `[0.85, 1.15]` and coverage `[0.88, 0.99]` the
   right tolerances for "gross miscalibration"? A tighter SE-ratio band of `[0.88, 1.12]` needs
   `R ≈ 500` for the same 0.90 joint pass (`n1_bands.py` with `DELTA_S = 0.12` and 8,000
   replicates: joint 0.920 at `R = 500`).
2. **Padded laws.** Is padding each point law to 20 covariates the right way to widen the
   covariate-count bound, given that the cell then differs from the primary-study law?
3. **Subset power by rescaling.** Is applying the SE mutation to the recorded `rho` an acceptable
   mutation control, given that it is arithmetically exact but runs no mutated source?
