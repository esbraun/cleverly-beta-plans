# X46 plan review (rev 2)

Reviewer: adversarial statistics and code review subagent, 2026-10-14. Plan `X46-plan.md` rev 2
(rev 1 at `_x46/X46-plan-rev1.md`; first review `X46-plan-review.md`). Code read at `cleverly-tmle`
`bb7a0ce`. `origin/main` moved to `300df99` (X38 #297, RM43 #298); finding m7 covers the effect.
Probes and logs: `_x46/review2/`. Every number below names its command and log. Interpreter:
`/home/claude/cleverly-tmle/.venv/bin/python` (written `PY` below).

**Verdict: amend then implement.** Rev 2 closes the blocker and the four majors of the first review.
The matrix rule for `covariance()` is coherent and correctly justified, and the even-`R` convention
is nonnegative definite and reduces to the shipped scalar rule. One new major remains. The survival
calibration cell moved from horizon 3 to horizon 2 for a "single-draw" reason that the pilot data
do not support. The move also selects the horizon where the repeat layer is least visible. The
amendments are local; no replan.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 |
| minor | 8 |
| nit | 8 |

## Closure of the first review's findings

| finding | closed? | evidence |
| --- | --- | --- |
| B1 `_narrow_bands` rebuilds the band from the central-draw curve | **closed** | `study.py:1734-1770` at `bb7a0ce` is as the review read it: the early return, then `simultaneous_bands(family, ..., random_state=method.runtime.random_state)`. Plan 3.1 `study.py` row routes `n_repeats > 1` through `median_bands` over `result.repeats` with `config.multiplier_seed`, and narrows each `repeats[r].estimates` in `_estimate_longitudinal` (`study.py:3600-3647`). Witness `test_causal_study_band_under_repeats_uses_the_median_rule` asserts the gap first; mutation M10 targets it. The family filter reads the combined (precedence) status, and precedence makes a combined `influence_curve` imply `influence_curve` in every draw, so the per-draw family is well defined. On new main the two functions sit at `study.py:1946` and `:3813` (m7) |
| M1 `contrast(transform=)` mixes scales; SDR `ratio()` checks the median | **closed** (residual m1, n4, n8) | `median_estimates` (`influence.py:1136-1247`) combines `part.psi` and drops `transform`, as the review said. Plan 1.1 and 3.1(a) move the median and the displacement to `inference_value` (`influence.py:818-826`), set `psi = T.inverse(t_med)`, keep `transform`, and raise on mixed transforms. `_wald_interval` (`influence.py:665-685`) then centres on `T.forward(psi)` and maps back, so the interval is the inference-scale Wald interval. `smooth_contrast` already raises when `T` has no finite value or slope at a draw (`results.py:250-257`); the plan wraps it with the draw-named text before any median. For a monotone `T` defined at every draw, `t_med` lies between two draw values and so inside the range of `T`, so the back-map is always defined. `refuse_sdr_scale` (`estimator.py:230-262`) gains `draw=`; `ratio()` reads `self[level].psi` today (`estimator.py:1376-1384`) and moves to per-draw. Even-`R` witnesses separate the scales; M11 and M12 target them |
| M2 law I mis-sized; laws not piloted | **closed** (residual major MA1, minors m4, m5) | Pilots re-run as the X46 estimator (`_x46/rem/pilot3.py` fits each sample at the three `CrossFitPlan(...).seeds()` and combines with the shipped `median_estimates`). The plan's numbers reproduce from the logs (check 4 below). Law I is at 40,000 with direct readings |
| M3 registry does not force consumers | **closed** (residual m7) | Plan 4.4 has five introspected tables (keywords, result surface, capability rows and sensitivity routes, data declarations, `CausalStudy` changed fields), checks that every named test exists, and lists the tests X46 creates. The X32a merge-order rule is in section 7 and in TRACKER line 134. Main now has a new `CausalStudy` design (`LongPanel`) that no table names (m7) |
| M4 Q1 source gate; even-`R` forms | **closed** (residual m3, n1, n2) | The first-hand read of pp. C29-C30 settles the variance form, the operator-norm matrix median and fixed `S`. The per-name rule is the 1x1 case of (3.14). The even-`R` convention is stated as a convention. `covariance()` ships under the matrix rule (2.8) |
| m1 band containment | closed | 2.5 and 4.2 reworded to "on the fixture"; `multiplier.py:307-330` has no floor at `z` (confirmed; a single curve returns `norm.ppf`, two or more an empirical quantile) |
| m2 band pass probability | closed | reproduced, check 4 |
| m3 nine-cell, primary, ladder probabilities | closed in form (residual m4) | `family.log`, `rule3.log`; the design test recomputes them |
| m4 vanishing witnesses | closed | (a) `>=` always, `>` after a checked precondition; (b) `treat_if_l2` vs `never`, correlation 0.653: unpaired over paired is `2 / (2 - 2*0.653) = 2.88` |
| m5 invariant edit | closed | section 6 row list matches the review |
| m6 docs list | closed except one line (m8) | `inference.md:479` is missing |
| m7 locators, comment count, replay | closed | `multiplier.py:262` confirmed; `methods.py:540` says 18 and the tuple holds 16; same-machine A/B replaces `replay --rtol` |
| m8 cloud run | closed in substance (n7) | the plan records Eric's request; TRACKER row 25 says "cloud in saved parts" but no TRACKER log line quotes the request or its message id |
| m9 sequencing | closed | step 7 waits on X19 S1/S2 |
| m10 red-cell reading | closed | 5.6 |
| m11 seeds under `None` | closed | one recorded `multiplier_seed`; `R = 1` unchanged (`estimator.py:3146`, `3781`, `3876-3895` confirmed) |
| m12 smallest rung | closed | control role; the shared rule is "coverage interval lies below nominal or clears the declared floor" (`cross-fitted-end-of-study-longitudinal-tmle.md:109`), which a conservative median rung passes |
| m13 point Q2 path | closed | recorded under Q2 |
| n1, n2 | closed | field `estimates`; arXiv theorem pages 26-27 |

## Row checks

| check | result |
| --- | --- |
| 1. B1, M1-M4 closed | yes; table above |
| 2. matrix rule vs scalar rule | coherent; findings m2, m3, n1, n2. Detail below |
| 3. transform handling | correct; findings m1, n4, n8 |
| 4. re-sizing, truths, `g_bounds`, budget, stability power | numbers reproduce; findings m4, m5; budget no finding (n6) |
| 5. MSM band | a powered control exists at zero cost: m6 |
| 6. survival horizon-3 move | not gaming in intent, but the stated reason is wrong: MA1 |
| 7. new code claims | confirmed except the items in m7, m8, n5 |

### Check 2 in detail: which rule each joint quantity uses

| quantity | rule in rev 2 | verdict |
| --- | --- | --- |
| `result[name]`, `ci`, `summary`, `to_frame`, `curve()`, `coefficients()` | scalar (3.14) per name | consistent |
| in-fit contrast, `contrast()`, `ratio()`, `rmst()`, `rmtl()`, `incidence_total()` | per-draw delta method, then scalar (3.14) on the derived scalar | consistent. An in-fit `ate_regimen[a vs ref]` and `contrast(lambda x: x[0] - x[1], [ey_a, ey_ref])` give the same number, because both are per-draw. Every number the package reports for a linear functional therefore follows one route |
| simultaneous band | `c_med = median_r c_r` (draw `r`'s curves and SEs; scale-free) times the scalar `sigma_med,j` | consistent. `c_r` carries only a correlation, so it mixes no variance rule. Joint level by Slutsky, as the first review found |
| `covariance(names)` | (3.14) matrix over the selected vector | the only matrix consumer. Its diagonal can differ from the reported variances, and it also changes with the selection (m2) |
| MSM joint Wald test | user-side `b' covariance(msm)^-1 b` | `LongitudinalResult` has no multi-parameter Wald method (`grep -n -i 'wald\|chi2' src/cleverly/longitudinal/estimator.py` finds only a See Also line at 1331), so nothing shipped mixes rules here |

So no shipped quantity mixes the two rules. The split is "one rule per target": a scalar target
uses scalar (3.14), and a selected vector uses matrix (3.14). That reading is coherent. The
justification is the plan's own 2.3-2.4 argument extended to matrices: each `n Sigma_r` is
consistent for `Var D*`, and each `n d_r d_r'` is `o_P(1)`, so every candidate and any convex
combination of two candidates is consistent. Corollary 3.3 states the same for DML estimators
(n2).

Even `R`: the mean of two nonnegative-definite candidates is nonnegative definite, because it is a
convex combination. For one name the candidates are the scalars `sigma_r^2 + d_r^2`, the two central
operator norms are the two central values, and their mean is `np.median`. So the convention reduces
to the shipped scalar rule, up to the last bits (m3). In any fixed direction `g`, `g' M g` is the mean
of the two candidates' quadratic forms, so the convention understates no direction relative to
the two candidates it averages. Its operator norm can still fall below every candidate's norm (n1).

---

## Findings

### MA1 (major). The survival calibration cell moved to horizon 2 for a single-draw reason that the pilots do not support, and the move hides the repeat layer's largest effect

**Claim in the plan.** 5.2 (3): "A calibration cell there would fail for a single-draw reason at
any affordable size, so the S calibration cell is the horizon-2 risk difference." 5.4 rule 4: "A
calibration cell whose single-draw reading cannot pass at the chosen size is not declared." The
remediation log for M2 says the same.

**Evidence.**

- Single-draw and median SE ratios at horizon 3, n = 8,000, from the same 2,000 samples
  (`_x46/review2/s_h3.log`; inline `PY -c` over `pilot3_g01{,b}_S_8000.csv.gz`, columns `psi0/se0`
  and `psi_med/se_med`): draw 0 **1.0387** (coverage 0.959), median **1.0481** (coverage 0.960),
  Monte Carlo SE 0.016. The 600 single-draw fits of `pilot_S_8000.csv.gz` read 1.0690.
- Pass probability of the `interval_calibration` rule at 4,800 rows (`rule2.cal_pass`, bias 0.03;
  `_x46/review2/s_h3_paired.log`): **0.636 at the single-draw ratio 1.039** and **0.302 at the
  median's 1.048**. So the single-draw cell is not a cell that "cannot pass at any affordable
  size". The plan's 0.000 (2,000) and 0.211 (8,000, 3,600 rows) in `rule3.log` are **median**
  readings, not single-draw readings.
- The paired repeat increment (median SE ratio minus draw-0 SE ratio), with a 99% bootstrap
  interval over samples (`s_h3_paired.log`): horizon 2 **+0.0014 [-0.0012, 0.0039]**; horizon 3
  **+0.0094 [-0.0005, 0.0206]**. The displacement share is 0.008 to 0.010 at horizon 3 and 0.001
  at horizon 2 (`pilot3_g01{,b}_S_8000.log`).

About 80% of the horizon-3 excess (0.039 of 0.048) is single-draw. The other 20% is the repeat
layer's own finite-sample conservativeness, which is the very property this row ships. Horizon 2
is the horizon where the repeat layer barely moves the interval. A green horizon-2 cell therefore
says little about the (3.14) variance under real split noise. This is not a blocker: the horizon-2
result is not wrong, and the rule was declared before any verdict. It is a gap in the row's
evidence, and the stated reason for the selection is factually wrong.

**Handoff.** The horizon-3 single-draw reading is in the plan's open items and in TRACKER log line
134. That line cites "X46-plan.md section 8"; the open items are in section 9 (n3). No owner row
exists, and the new evidence page as specified in section 6 does not state it.

**Remediation (in this row).**

1. Correct 5.2 (3), 5.4 rule 4 and the M2 log row. The single-draw horizon-3 cell would pass with
   probability about 0.64 at 4,800 rows. The median reading (1.048, pass 0.30) is what fails, and
   about a fifth of its excess is the repeat layer.
2. Keep horizon 2 as the declared calibration cell if the parent agrees. Then add a declared
   **repeat-increment** cell at horizon 3. Its statistic is the paired difference of the median
   and draw-0 SE ratios, read off the same fits (draw 0 is already recorded, 5.6). The positive
   gate is an upper bound derived before the run from the displacement share. The plan's own 2.4
   bounds the increment by the median displacement over `sigma_med^2`, so `sqrt(1 + share) - 1` is
   about 0.005 at share 0.01. A declared ceiling of 0.03 is about 2.5 times the observed 99% upper
   end. The design test computes its pass probability from the pilot. The cell isolates the repeat
   layer from the single-draw conservativeness. Alternatively, declare horizon 3 as an ordinary
   calibration cell with its computed pass probability (0.30) stated before the run, read by 5.6.
   That route is weaker, because 5.6 would call a red median over a green draw 0 a repeat-layer
   defect suspect, while it is the documented finite-sample property.
3. The new page states the horizon-3 single-draw SE ratio (1.039, coverage 0.959, 2,000 samples)
   and why the calibration cell is horizon 2. The parent files the reading as an owner row for
   survival LTMLE in TRACKER, not only as a log line.

### Minor

**m1. Status precedence is not specified for the per-draw consumers.** 2.6 applies
`precedent_status` before `median_estimates` for the combined estimates. The per-draw route of
`contrast()`, `ratio()`, `rmst()`, `rmtl()` and `incidence_total()` calls `smooth_contrast` on
`repeats[r].estimates`. `smooth_contrast` inherits each draw's own status (`results.py:234`,
`status = inference_status(estimates, chosen)`). If draw 1 stamps `constant_node_plugin` on a level
and draws 0 and 2 do not, the three per-draw contrasts carry different statuses. `median_estimates`
then raises "declares different inference statuses" (`influence.py:1196-1203`) on a public call of a
fit that succeeded. The same gap applies to `median_covariance` (which status labels the matrix as a
diagnostic) and to `median_bands`. 4.1 also asserts that draw `r` equals a single-draw fit "field
for field", so stored per-draw estimates cannot simply be re-stamped. Remediation: `median_derived`,
`median_covariance` and `median_bands` apply `precedent_status` over the draws to each per-draw
result before they combine it. Extend `test_status_is_the_precedent_of_the_draws` to `contrast()`,
`ratio()` and `covariance()` on the same synthetic mixed-status fixture. Add one line to 2.6.

**m2. `covariance(names)` depends on the selection, which 2.8 does not say.** Under the matrix rule,
the selected draw depends on which names are selected. So `covariance([a, b])[0, 0]` and
`covariance([a, c])[0, 0]` can differ, as both can differ from `result[a].variance`. 2.8 rejects
option B with reason (1), "a reported interval must not move when an unrelated parameter joins". The
same property now holds for the `covariance()` diagonal, so the plan should state it rather than
leave the reader to infer it. `estimate_covariance` documents the opposite for one draw: "an
estimate's diagonal entry does not depend on which other estimates are selected"
(`results.py:172-173`). The plan keeps that helper and adds `median_covariance` beside it, so the
helper's sentence stays true, but `LongitudinalResult.covariance`'s docstring and `inference.md`
must not inherit it. Remediation: state in 2.8, the docstring and `inference.md` that under repeats
the matrix is (3.14) for the selected vector, so its entries depend on the selection. Add that
property to `test_covariance_can_differ_from_the_reported_diagonal`: two selections sharing name
`a`, with the gap asserted first on the fixture. This is a documentation and witness fix. Option A
remains the right choice.

**m3. The "exact identity" `covariance([name])[0, 0] == result[name].variance` is false at the last
bits.** The scalar rule adds `part.variance`, which is `influence_variance` = `np.var(ddof=1)/n`
(`cluster.py:152`). The matrix rule builds `Sigma_r` with `estimate_covariance` → `influence_covariance`
= `np.cov(...)/n` (`cluster.py:380`). These differ in the last bits. Command
(`_x46/review2/ulp.log`): `PY -c` with 200 normal vectors of length 2,000, comparing
`influence_variance(ic)` with `influence_covariance(ic.reshape(-1, 1))[0, 0]` printed
`vectors where influence_variance != influence_covariance diagonal (of 200): 100`. Remediation: 2.8
says "equal to rounding". `test_one_name_covariance_is_the_reported_variance` uses `rtol=1e-12`.
Alternatively, `median_covariance` builds each candidate's diagonal from `part.variance`, which makes
the identity exact and keeps the off-diagonals from `estimate_covariance`. That alternative is
better, because the identity then holds bit for bit at every `R`.

**m4. The calibration family probability at 4,800 sits on the threshold, and it ignores pilot
uncertainty.** Command: `PY _x46/review2/fam2.py` (`fam2.log`), the plan's `family.py` cells with
more digits: at 4,800 the independent product is **0.94920** and the "effective" product
**0.95009**. The plan's rule 3 asks for at least 0.95. So the independent product fails it and the
effective product passes by 1e-4. Both products plug in point readings. The two binding cells are
read from small pilots. At one Monte Carlo SE from the reading, the single-cell pass probability at
4,800 falls to **0.629** (M at ratio 1.039, against 0.973 at 1.023) and to **0.210** (I x2 at ratio
0.948, against 0.979 at 0.976) (`fam2.log`). The M reading also moved between pilot batches: 1.065
on the first 600 samples and 1.006 on the next 1,400 (`pilot3_g01_M_8000.log`,
`pilot3_g01b_M_8000.log`). Remediation, under the best-option rule: (a) the design test reports a
predictive pass probability that integrates the pilot's Monte Carlo error. (b) Take 6,000
replications, where the products are 0.98785 and 0.98792 (`fam2.log`); the cost is about 8.8
CPU-h (calibration 35.0 → 43.8). (c) Or pilot M and I further before the declaration (M: 2,000
more samples, about 0.4 CPU-h). Replications do not rescue a true ratio of 1.04 (6,000 rows:
0.749). So (c) matters more than (b) for M.

**m5. The law-I stability cell must name a split-dependent estimand.** For IPSI at 40,000,
`ey_regimen[natural course]` has zero split displacement in 99.5% of samples, and its median equals
draw 0 exactly. The tilt-1 plan value does not depend on the split. Command (`_x46/review2/split.log`):
`PY -c` over `pilot3_I_40000.csv.gz` grouping `median_disp / se_med^2` and `|psi0 - psi_med| / se_med`
gives `frac_disp_zero 0.995` for natural course and 0.000 for the four other names (contrast
displacement 0.008-0.011 SE). A stability ratio on that name is 0/0. 5.2 does not say which name the
law-I cell reads. Remediation: the cell reads `ate_regimen[odds x2 vs natural course]`, or a
declared list of names, which excludes the natural course. The design test asserts a nonzero
split spread on the chosen name. On law D the cell keeps its power at 8,000. Command:
`PY _x46/review2/stability_D8000.py 120` (`stability_D8000.log`; one fixed sample, 120 fold-seed
trials, LTMLE, `g_bounds` 0.01): `ate_regimen[always vs never]` ratio **0.648, 99% [0.531, 0.781]**;
`ate_regimen[treat_if_l2 vs never]` **0.618 [0.512, 0.757]**. With 400 trials the upper end sits
further below 1. M1 gives exactly 1. No other finding on stability power.

**m6. The MSM band can have a powered control at no extra cost.** The plan reports the M band
and does not declare it, because the pointwise pair covers jointly 0.940 to 0.948. That reason is
not cost, but the lack of power is a property of the parametrization. Command:
`PY _x46/review2/msm_corr.py` (`msm_corr.log`; 2,000 median rows at 8,000):
`corr(b0,b1) -0.941`, Gaussian pointwise joint coverage 0.9342. Re-centring the duration term at
`m* = -cov(b0, b1)/var(b1) = 1.2274` gives correlation 0.000 and a pointwise joint coverage of
**0.9025**. The control-failure probability at 4,800 rows (`rule3.band_pass`, `band.log`) is
**1.000** at 0.9025, against 0.139 at 0.934 and 0.002 at 0.940. The slope coefficient and its
influence curve do not change under a shift of the covariate, so the M calibration cell is
unchanged. The intercept truth becomes `b0 + m b1`, still exact through the same projection
(`longitudinal_msm_properties.coefficients`). Remediation: fit law M with the working model on
`duration - m`, with `m` from the exact EIF covariance (`influence_curves()`), so that the exact
correlation is near 0. Declare the M band with `pointwise_joint_control`, and assert the control
power in the design test. Cost: none, because the M fits are the same in number. If
`declared_msm` cannot take a shifted covariate, say so and keep the band reported. Also correct
5.4: the M pointwise range is 0.940 to 0.948 (`rule3.log`); 0.954 is the band's coverage.

**m7. Main moved after `bb7a0ce`.** `git log bb7a0ce..origin/main` shows X38 (#297) and RM43
(#298).
- Anchors shift. In `study.py`, `_narrow_bands` moves to 1946 and `_estimate_longitudinal` to 3813
  (+212). In `estimator.py`, `covariance` moves to 1193, `_validate_settings` to 3051 and `_folds`
  to 3882 (+5 or +6). `LongitudinalConfig` gains `panel` (`estimator.py:820-875` on main), which
  `describe()` prints, so the `R = 1` golden record must be captured at the new base.
- X38 adds the `CausalStudy` design `LongPanel` (`study.py:1111` on main) and
  `LongitudinalData.from_long_panel`. The registry's data-declaration table (4.4) lists outcome
  kinds only. Add a row for the long-panel container: a repeated `LongPanel` fit keeps the
  `panel` line in `describe()` and reproduces the wide fit per draw.
- RM43 narrows the point bootstrap licence: a cross-fitted point fit's bootstrap now prints as a
  diagnostic (`tmle.py` diff, `bd5ff69`). The Q4 asymmetry sentence for `cv-tmle.md` should read
  "the point engine allows the bootstrap with repeats, as a diagnostic".
- `serialize.py` now writes with `cloudpickle`. This does not change the plan's "persist `repeats`
  and `multiplier_seed`".

**m8. One docs sentence is missing from section 6.** `docs/technical-reference/inference.md:479`
reads "A repeated cross-fitted fit reports no covariance." It becomes false for longitudinal fits.
The first review listed it (m6). Rev 2 lists `:92`, `:414`, `:451` and not `:479`. Scope it to point
treatment. The same holds for `cv-tmle.md:142-143` ("Repeated fits therefore refuse joint covariance
and post-fit contrasts"), which section 6 covers in substance; name the lines.

### Nits

- **n1.** At even `R` the averaged matrix can have an operator norm below every candidate's norm.
  `PY -c` (`ulp.log`): candidates `diag(1, 0)` and `diag(0, 1)`, each with norm 1, average to norm
  `0.5`. The docstring must not say that the even-`R` result "has the median operator norm". Say
  "the mean of the two candidates with the central operator norms".
- **n2.** `docs/references.md:217-223` records that Corollary 3.3 holds "under the paper's DML
  assumptions" and "does not establish that a targeted MAR plug-in satisfies those assumptions".
  2.3 ("This is Corollary 3.3") and 2.8 reason (4) ("Both options are covered by Corollary 3.3")
  should cite the plan's own 2.3-2.4 argument as the justification, with Corollary 3.3 as the DML
  analogue. The argument holds without the corollary.
- **n3.** Inconsistent numbers. 5.2 says horizon-3 draw 0 at 8,000 is "of 3,000 pooled samples";
  the data are 2,000 (`s_h3.log`), as the open-items row says. `family.log` gives I x2 0.921 at
  3,600 and `rule3.log` gives 0.917. TRACKER line 134 cites "section 8" for the open items, which are
  in section 9.
- **n4.** Name the draw for every per-draw refusal that `median_derived` can surface, not only the
  transform refusal. `contrast(..., scale="ratio")` on an `SDR` fit hits `smooth_contrast`'s "a
  ratio-scale contrast needs a positive value" (`results.py:244`) with no draw named, because
  only `ratio()` calls `refuse_sdr_scale`. A generic `draw {r} of {R}: {message}` wrapper covers both.
- **n5.** The sizing helpers `projected` and `bias_pass_probability` that 5.4 cites exist only on
  the X19 branch (`git show e288b730:tests/unit/test_longitudinal_incremental_design.py`, lines
  280-298). Main has `tests/diagnostics/x19_sizing/` but not those functions. The X46 design test
  must own them or import them after X19 merges.
- **n6.** Budget: no finding on the arithmetic. The plan's 50.8 CPU-h reproduces from 5.8:
  primary 38,208 s, calibration 114,624 s plus 10%, stability 11,232 s, ladder 7,440 s. Sampling
  time is excluded: `pilot_C_8000.log` reads 0.91 s per fit including `sample_clustered` against
  0.34 s per draw without it. That adds about 0.5 s per law-C replication, under 1 CPU-h, inside
  the 60 CPU-h plan. Peak memory 324 MB (`mem_I.log`) confirmed.
- **n7.** Record the message id or a quotation of Eric's 2026-10-14 cloud-run request in TRACKER's
  log, so that the HANDOFF condition 1 record is primary.
- **n8.** `T.forward(T.inverse(t_med))` differs from `t_med` in the last bits, so the witness
  "interval equals the inverse-mapped Wald interval" uses `rtol=1e-12`.

---

## Check 4: the pilot numbers and the laws

| claim | verdict | command / log |
| --- | --- | --- |
| law I at 40,000: contrast bias -0.091 and +0.103 SD, SE ratios 0.995 and 0.976, primary 0.954, calibration 0.921/0.998 at 3,600 and 0.979/1.000 at 4,800 | reproduced (0.917 in `rule3.log`, n3) | `_x46/rem/rule3.log`, `family.log`. The 600 samples are 200 three-draw samples plus 400 single draws (`pilot3as_I_40000.csv.gz`), as the plan says. The three-draw subset shows median = draw 0 to three decimals, so the stand-in is fair |
| laws D, S, C, M at 8,000; calibration cell SE ratios 1.009/0.988 (D-LTMLE), 1.007/0.985 (D-SDR), 1.009 (S h2), 1.005 (C), 1.023 (M) | reproduced | `rule3.log`, `family.log` |
| D-SDR reading at 8,000 pools 600 SDR samples with 2,000 LTMLE samples | disclosed, and justified | `rule3.py` `FILES["DS"]`. On 3,000 shared seed-name pairs the 99th percentile of the SDR-minus-LTMLE gap is at most 0.0035 SE in psi and 0.001 relative in SE (`_x46/review2/sdr_vs_ltmle.log`) |
| family pass probability 0.95 at 4,800 | at the threshold (m4) | `fam2.log` |
| exact truth of `LAW_CK` | **confirmed** | `PY -c` (`lawck.log`): `common.truth(LAW_CK.marginal, ARMS, name)` equals the mean of the two halves' truths to `8.9e-16` for `ey_regimen[always]`, `ey_regimen[never]`, `ate_regimen[always vs never]`. The halves change only `L2` and the outcome mean (`_clustered_conditional`, `discrete_law_longitudinal_incremental.py:509-516`). The treatment and censoring conditionals read only observed history, so `A_t` is independent of the cluster effect given the observed past, and the marginal g-formula is the causal mean |
| law C clusters | confirmed | `sample_clustered(n, 10, seed)` gives 800 clusters at 8,000; `FEW_CLUSTER_THRESHOLD = 40` (`_inference_status.py:65`) |
| law D `g_bounds` 0.01 never binds at the truth: node probabilities at least 0.25, cumulative products at least 0.0156 | **confirmed** | `PY -c` (`_x46/review2/gb.log`): `min node prob 0.25`; minimum cumulative product over the three study regimens: never 0.0703, always 0.0352, treat_if_l2 0.1055. 0.0156 = 0.25 x 0.5 x 0.25 x 0.5 is the bound over every path. `g_bounds` is cumulative (`resolve_cumulative_g_bounds`, `estimator.py:151`); `DEFAULT_LTMLE_G_BOUNDS = (0.01, 1.0)` (`utils/bounds.py:36`) |
| laws S and C under `common.G_BOUNDS = (0.01, 1)` | **not checked by the plan; no binding** | `PY -c` (`gbS.log`) over the incremental probe conditionals for 3 nodes: minimum cumulative product 0.0714 (never) and 0.0401 (always). Add laws S, C and I to the design test's non-binding assertion |
| catastrophic draw under 1e-8 (seed 46100277, SDR psi -64,178) | consistent | `pilot3_DS_2000.log`: draw-0 SE ratio 0.022 against median 1.072. The median absorbed the bad draw, which is the robustness the repeat layer offers. The `g_bounds` change is not gaming: it improves the single-draw estimator and does not make a repeat-layer gate easier |
| budget about 51 CPU-h, plan 60 | confirmed (n6) | arithmetic above |
| repeat-stability power at the new sizes | law D confirmed; law I needs a named estimand (m5) | `stability_D8000.log`; `split.log` |
| "reuse one draw" (M1) still has power | yes | under M1 the three draws are identical, so the median equals draw 0 in every trial and the ratio and every bootstrap replicate are exactly 1; the upper endpoint is not below 1 |
| band pass at 4,800 | reproduced | `PY -c` with `rule3.band_pass` (`band.log`): 0.930 → 0.492, 0.935 → 0.914, 0.940 → 0.998, 0.970 → 0.968 |

## Check 7: new code claims opened

Confirmed at `bb7a0ce`: `multiplier_critical_value` at `multiplier.py:262`; `precedent_status` at
`_inference_status.py:380`; `FEW_CLUSTER_THRESHOLD` at `:65`; band refusal under a t reference and
`random_state=self.random_state` (`estimator.py:3768-3784`); `repeats < 1` the only refusal
(`crossfit.py:289-290`); `_REPEATED_BANDS_REASON` (`tmle.py:455-462`); fresh seeds per draw
(`tmle.py:2963-2978`); `_folds` (`estimator.py:3876-3895`); learner `random_state` (`3146`);
`fold_fingerprint` (`provenance.py:70`); `influence_curves` (`base.py:865-867`); `smooth_contrast`
(`results.py:183-271`); `estimate_covariance` (`results.py:163`); `refuse_sdr_scale`
(`estimator.py:230-262`); `clustered_crossfit_ltmle.py` uses the law's own mechanism and
quasi-binomial regressions (module docstring lines 4-5); the shared ladder control rule
(`cross-fitted-end-of-study-longitudinal-tmle.md:109`); `inference.md:92`, `:186`, `:414`, `:451`;
`architecture-invariants.md:159`, `:164`; `test_causal_study.py:1142`, `:1175-1190`; `G_BOUNDS`
reason (`longitudinal_incremental_common.py:64`). The exceptions are m7 (main moved), m8
(`inference.md:479`) and n5 (X19 helpers on a branch).
