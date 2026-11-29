# X81 plan review 1

**Verdict: amend then implement.**

Read: `rows/X81/plan.md` rev 1 at plans `87031dea` (the file is byte-identical to plan commit
`4a8d9a7`; `git diff --stat 4a8d9a7 87031de -- rows/X81/plan.md` is empty), plus
`rows/X81/sources.md` from plans `origin/main` `4dcd522` (plans #934, the local WP302 read).
Code at cleverly-tmle `197a7f5c`.

Counts: blocker 0, major 3, minor 6, nit 2.

## Verified plan claims

| claim | verdict |
| --- | --- |
| R16 at `iptw.py:243-249`, raised at `427-428`; R17 at `251-258`, raised at `1124-1129`; `OPERATION_REFUSALS["truncation_curve"]` at `288-294`; R3 text via `target_refusal("an MSM")` (`340-358`), alternative `_TMLE_ALTERNATIVE` = "Use TMLE, which estimates it." (`199`) | true |
| `fit_fold_mechanisms` runs `K` full cross-fits with fold `k` masked (`_nuisance.py:3820-3957`), `fit_inner_designs` is the pair loop with `only=later` and companion stacks, diagonal = production copy (`3726-3773`) | true |
| Cache bit-identity, including a seeded random forest. Learners are resolved once per draw with the draw seed (`iptw.py:1242-1257`) and cloned per fit (`learners/_fitting.py:261`; `sklearn.clone` deep-copies a `RandomState` param); training rows are `train[mask[train]]` (`_nuisance.py:1425`) with `train = flatnonzero(assignment != fold)` (`crossfit.py:480-482`), so pair `{k,m}` gets the same sorted rows, weights, groups and params from either side. `cache_proto.py` rerun: off-diagonal, diagonal-vs-production and end-to-end (production and NaN diagonal) bit-identical on all five configurations (P logistic, seeded RF, MA composite, CN, M three-arm) | true |
| Diagonal unread: overwritten at `iptw.py:1594-1597` (`slab[own, rows] = g`) and `864-866`; `at_fold` / `composite_state` / `missingness_at_realised_arm` are row-wise (`_nuisance.py:893-912`, `iptw.py:1712-1776`) | true |
| (b) indicator `np.where(recorded, chosen, 0)` with `recorded = isfinite(view.treatment) & view.observed` (`iptw.py:1430-1476`), `composite_view` sets `treatment` NaN where `Delta_A Delta = 0` (`composite.py:171-198`), so `I = Delta_A Delta 1{A=d(W)}`; the stochastic regime uses composite one-hot arm keys with `T = q(a|W) Y` | true |
| (b) regime keys use the same fold-wise `_solve_key` path as the composite arm keys (`fold_propensity · arm_weights`, `iptw.py:1749-1752`), so F21 term [B] (`roadmap.md:2446-2452`) does not arise; points only (`_has_known_keys` false under missing data, `iptw.py:1066-1072`) | true |
| (a) `median_estimates` is the coordinatewise median on the inference scale (log for ratios) with variance median{σ²_r + (ψ_r − ψ̃)²} (`inference/influence.py:3133-3290`); plug-in SE = sqrt of that variance (`1651-1660`); central-draw curve, mean of the two central at even R | true |
| Chernozhukov et al. Definition 3.3, (3.13), (3.14), Corollary 3.3 (arXiv v6, read here: `curl https://arxiv.org/pdf/1608.00060v6` + `pdftotext`, lines 1983-2030) | text as quoted; but see finding 6 on "its proof" |
| (a) per-draw H2 expansion, `|median(a+ρ_r) − a| ≤ max|ρ_r|`, variance step 3 | sound |
| Band preflight at `tmle.py:3445-3458` refuses on `simultaneous and len(estimands) > 1` regardless of whether a band would be built; construction-site backstop `3906-3927`; text `_REPEATED_BANDS_TEXT` (`697-701`) | true |
| Inherited in-sample repeats refusal text (`learners/crossfit.py:338`) | true |
| `point_key` appends `repeated` (`_support.py:1197-1200`); AI rows and `_AI_EPSILON_PATH` (`_support_rows.py:3225-3504`); owner map key at `2890` | true |
| `truncation_refusal` early return for `adaptive_iptw` (`positivity.py:1432-1433`), `refits_reduced_regressions` DRTMLE-only (`1378-1398`), `_TRUNCATION_RULES` (`1369-1375`), every curve point is `median_estimates` over per-draw `retarget` (`1647-1665`), known-grid admission (`1573-1611`) | true |
| `solve_bounded_mechanism` solves the score at the clipped tilt (`fluctuation/mechanism.py:644-685`) | true |
| (d) `fixed_replay_refusal` adaptive branch (`_simulated_confounding_fixed.py:55-71`), `_FrozenRegime` carries `density_kind` (`140-150`), `_freeze_regimes` (`237-289`); the known-mechanism flip is built from `result.data.known_treatment` with no axis branch (`simulated_confounding.py:2115-2135`) | true (the plan's "confirm it is axis-agnostic" resolves to yes) |
| Study fallthrough `implementation_gap` citing X81 (`study.py:7261-7266`) | true |
| `ey_obs`-alone AdaptiveIPTW "still runs a treatment learner, so `_refuse_natural_course` would not catch it" | **false** (finding 2) |
| Gate-study readings: `ey1__level_set_breaking` −0.690 (R 1,200), `rm_d__untargeted` −1.243, `rm_d__targeted` −0.039 (R 800), known calibration SE ratios up to 1.0246 (`tests/canonical/adaptive_iptw/properties.csv`) | true |
| `sizing.py` numbers (cell 0.9974 / 0.9992, family20 0.949 / 0.984, bias 1.000 / 0.999, controls 1.000) | reproduced; but see finding 3; 5.2's "0.94" is 0.926 (finding 10) |
| X81 references in `src/`, `tests/`, `docs/`: `iptw.py:248,257,293,1013`; `_nuisance.py:3852`; `_simulated_confounding_fixed.py:55,71`; `study.py:7264`; `test_simulated_confounding_gate.py:189`; `test_adaptive_iptw_refusals.py:282,330`; `scope-and-refusals.md:266,267,279`; `validation-methods.md:1988`; `adaptive-iptw.md:312,315`; `roadmap.md:74,140,1531-1548` | every one is in the plan's code or page list (roadmap 74 and 140 fall under "every link"/the PR 5 grep) |

## Findings

### 1. major: part (c) attributes every truncation point to Lemma 2, which covers only bounds that do not bind in the limit

Evidence. `rows/X81/sources.md` (first-hand WP302 read, plans #934): Lemma 2 (p. 28) has no
bound and no loop; it holds for any g*_n solving the score *with* R1, R2, R3 = o_P(n^-1/2),
which need ḡ*_n → ḡ0. The only bound in the paper is the positivity remark after Theorem 1
(p. 6). Nothing covers several bounds. Plan 2.4 says "This is the estimator of Theorem 1 at that
bound … the bounded solver solves the score at the truncated mechanism, so Lemma 2 covers each
point", and Q6 recommends "the lemma's hypothesis is met by construction". Solving the score is
only the hypothesis. At a bound that binds on g0 on positive mass (the plan's own smoke: the 0.2
bound moves `ate` by 0.0196 on law P), g* does not converge to g0, R1-R3 fail in general, and no
source says what the point converges to. Section 5.3 then counts these points as "a point-only
fit that the `AI.points_*` rows cover", but every registered cell used `g_bounds=(0.01, 0.99)`,
which does not bind on those laws; a binding-bound point is outside every measured configuration.

Remediation.
- Rewrite 2.4 and the PR 4 docstring/contract paragraph: Lemma 2 covers a point only when the
  bound does not bind in the limit (l < inf g0 for the treatment factor; the same for each
  observation-factor floor on the mechanism axis), under the same conditions as the fit. At a
  binding bound the point is the package's own descriptive step (a truncated functional), with no
  limit claim and no source, and the curve makes no joint statement across bounds.
- Keep intervals only on known-mechanism points at admitted pairs. Add a unit witness at a
  *touching* admitted pair (a declared value exactly equal to the bound, which `_moved_known_count`
  admits) showing the point equals the fitted interval's construction, or exclude touching pairs
  from the default grid; the plan's parenthesis "the bounded solver still solves the score" is not
  the argument.
- Reword 5.3: (c) has no study because it is descriptive, as the longitudinal replay is, and copy
  that page's disclaimer (`evidence.md:557-561`: no interval coverage, no preferred bound,
  registered rows remain evidence for their fixed-bound points only), rather than "each point is
  a registered configuration".
- Section 0: Theorem 1 does not "assume" ḡ*_n bounded away from 0; it is the sufficient
  condition in the remark after it (p. 6). Update Q6 as answered and add the two further print
  errors of `sources.md` to the docs list (finding 9).

### 2. major: the new natural-course `truncation_curve` refusal is redundant for `ey_obs` and wrong for `par`/`paf`

Evidence. `_is_natural_course` is `has_missing_outcome and estimands == ("ey_obs",)`
(`tmle.py:439-461`), and `_nuisances` passes `fit_treatment=not natural_course`
(`iptw.py:1227-1235`); the comment at `1224-1226` is about the complete-data `ey_obs`. Run
(`rows/X81/proto/nc_check.py`, law CN, n 2,000, saturated learners):

```
['ey_obs'] fits_treatment= False estimates= ['ey_obs']
['ey_obs', 'par'] fits_treatment= True estimates= ['ey_obs', 'par']
```

So on `ey_obs` alone `truncation_axis(None)` already resolves to the mechanism axis
(`positivity.py:1234-1258`) and `_refuse_natural_course` already refuses `mechanism=False`
(`1295-1314`). `par` and `paf` read the reference-arm key, whose composite mechanism contains
g, so a g(W) bound does move them; the plan's rule "reports `ey_obs` (or `par`, `paf`) alone"
would refuse a well-posed request with a false sentence.

Remediation. Drop `_refuse_iptw_natural_course_g_axis` and the `truncation_axis` change. Test
that an `ey_obs`-alone AdaptiveIPTW fit raises the existing `api_redirection` text and that
`None` resolves to the mechanism axis; test that a `par`/`paf` fit's g-axis curve moves the
reference-arm key (nonzero witness). Decide explicitly, with a test, what a complete-data
`ey_obs`-alone fit does on the g axis (every point equals the sample mean).

### 3. major: `adaptive-iptw-repeats` is sized at SE ratio 1 although the same 20 cells have 2,000-draw readings that put the family pass probability near 0.23 at R = 3,600

Evidence. The 20 single-draw cells the repeated cells mirror read SE ratios 0.969 to 1.025 at
R = 2,000 (`properties.csv`, `interval_calibration/*known_arms*|*known_regimes*`). With the plan's
own `sizing.se_ratio_pass(R, ratio, 0.05)` at those ratios:

```
3600 family 0.229 (min cell 0.808)   4800 0.647   5600 0.826   6400 0.921   8000 0.985
```

The plan's fallback is a 400-draw pilot fed to the arm-pooled predictive rule. At R = 400 the
SD of an SE-ratio estimate is sqrt(0.5025/400) = 0.035, half the 0.07 half-band, which is the
case where `guide/studies.md` ("Sizing", lines 133-139) says the predictive rule "cannot size the
family at any R". The plug-in figures overstate departures (the readings carry SD ≈ 0.016 of
noise, and pairs such as `ey0__known_arms`/`ey_never__known_regimes` are the same estimate,
both 0.987605), so the truth is between 0.23 and 0.98; the plan computes neither end.

Remediation. Make the 2,000-draw gate readings the predictive-rule input (the median of five
near-identical H2 draws differs from one draw by 2-5% of an SE, plan 5.1), with the 400-draw
repeated pilot as a check that the repeated cells sit where the single-draw ones do. Compute R in
the design test from that predictive distribution, accounting for the exact and near-exact
duplicates (targeted vs one-step, `ey0` vs `ey_never`) as correlated rather than independent.
Budget for the R it returns (each extra 400 draws is about 0.73 CPU-h). Record in the declaration
that a ratio near 1.02 on the `ate`/`rr`/`or` cells is the expected reading, so the red-cell
reading of a 1.02-1.03 row is declared before the run.

### 4. minor: repeated draws do not redraw the reduced regression's seed, so 2.3's text and test 4.3 item 2 are wrong for a stochastic reduced learner

Evidence. `_reduced_learner` resolves without a seed (`iptw.py:1520-1524`), so it takes
`self.random_state`, not the draw seed (`tmle.py:5952-5973`); the treatment and missingness
learners take the draw seed (`iptw.py:1248-1257`). DRTMLE does the same on purpose
(`drtmle.py:733-740`, `1602-1607`). Plan 2.3 says each draw redraws "the inner Super Learner
folds"; 4.3 item 2 compares draw r to a `repeats=1` fit "at that draw's seed", which seeds the
reduced learner with `seed_r` and differs for a Super Learner or seeded forest.

Remediation. State the convention in 2.3 and the contract (the reduced regression is unseeded so
that `retarget` reproduces the fit; draws vary the outer split and the mechanism learners). Build
the item 2 comparison with the draw's split (`SplitPlan`) and the base `random_state`, and add one
stochastic reduced learner case that pins the convention.

### 5. minor: the plan counter has no `only=`

Evidence. `FitCounter.cross(learner, target, folds, *, task, fit_mask, constant_skip, stack)`
(`_planned_fits.py:868-878`). Plan 3.1 asks for "one `counter.cross` per k with `only` set to the
later folds, or the counter's equivalent".

Remediation. Name the change: add `only=` to `FitCounter.cross`/`count_cross_fit` (or count
`len(later)` fits per k by hand), and keep 4.1 item 5's plan-equals-spy test.

### 6. minor: part (a) source wording

Evidence. arXiv v6 prints Corollary 3.3 with no proof (`dml.txt` lines 2026-2030; no "Proof of
Corollary 3.3" in the text). Plan 2.3 step 2 says "Its proof uses only the first-order equivalence
of each draw". The cited "established step", verdict (k) (`natural-extension-verdicts.md:45`), is
a point-only C-TMLE path (`generated_design_plugin`) and is not an interval precedent; the
roadmap's standard-step table (`roadmap.md:270-282`) does not list a split median.

Remediation. Let the plan's own three-step argument carry the claim (it is complete and correct),
cite Corollary 3.3 as the published statement of the same result under DML assumptions, and cite
the shipped interval precedents (TMLE `repeats`, `DRTMLE` at `drtmle.py:733-746`) instead of
verdict (k).

### 7. minor: Q1 rewrites the row's own acceptance line

Evidence. Q1 recommends that PR 4 reword `roadmap.md:1547-1548` to "a registered study for each
request that adds a repeated-sampling claim".

Remediation. For (d) the reading is sound: a cell is a direct fit of a covered configuration on
the cell's law, and a known-mechanism cell declares the exact flipped mechanism
(`simulated_confounding.py:2115-2135`). For (c) it holds only after finding 1 (descriptive
curve). Record the reading in the plan and ask the coordinator to confirm it; do not edit the
acceptance line inside the row's own PR.

### 8. minor: the `rm_cf_d__untargeted` control power is copied from the in-sample sibling

Evidence. Plan 5.2 sets its power from the in-sample `rm_d__untargeted` reading (−1.24 SD).
`guide/studies.md` "Power cells": compute from the declared contrast. The cross-fitted fit's
untargeted bias under `CellFrequency(shift=_rule_shift, size=2.0, n=n)` is computable from the
exact law.

Remediation. Compute the predicted untargeted bias of the cross-fitted fit (ii) in the design
test from the exact law and the declared shift, and the control power from it.

### 9. minor: docs list misses the new source findings

Evidence. `sources.md` records two further WP302 print errors (Lemma 1's proof sign; Lemma 2's
R1 uses Q̄^r_n for Q̄^r_{0,n}) and the Lemma 2 page (p. 28). The contract page records three
defects and cites "Lemmas 1 and 2, pp. 27-28" (`adaptive-iptw.md:112`).

Remediation. Add `adaptive-iptw.md` ("Three defects of WP302" and the targeting row) and
`references.md` (the WP302 entry) to PR 4's page list.

### 10. nit: arithmetic in 5.2

`0.9847**5 = 0.926`, not 0.94 (0.94 is the four-row product). The conclusion (choose R = 800)
stands.

### 11. nit: repeated support rows' kinds

`AI.known_arms.targeted` has `kinds={"point", "wald", "band"}` and a band cell
(`_support_rows.py:3290-3301`). Say that the `.repeated` rows carry `point` and `wald` only.

## Checks with no finding

- Cache seeding and bit-identity (row check 1): no finding.
- Part (a) as a natural extension, H2-only intervals, the variance rule, and the `vl1` non-H1
  control (deterministic level-set-breaking error, so the median keeps the −0.69 SD term; power
  1.000 at R 800): no finding beyond 3, 4 and 6.
- Part (b) construction and F21: no finding.
- Part (d) code path and MSM redirect: no finding.
- Tests: every vanishing component in 4.1-4.5 has a mutation control or witness; no finding beyond 2.
- Plots and assessment: the public plot list (`plotting.__all__`) also holds `targeting` and
  `zipper`, which take other inputs (`test_plotting_result_matrix.py:98-99`); no result class,
  method, engine, family, estimand or support-key value is added. No finding.
- Open questions: Q1 see 7; Q2 see 3; Q3 accept 5; Q4 accept draw 0 in `extra`; Q5 accept refuse;
  Q6 answered by `sources.md` (finding 1); Q7 accept no MSM.

## Remediation (plan rev 2)

| finding | decision | sections changed | reason for a rejection |
| --- | --- | --- | --- |
| 1 (major) Lemma 2 covers only bounds that do not bind | adopted, with one refinement: the covered case is "the bound does not clip $g_0$" ($l \le g_0 \le u$), touching included, because clipping onto an interval that contains $g_0$ is non-expansive; the touching-pair unit witness is added rather than excluding touching pairs | Summary, 0, 1 (What ships 4), 2.4, 3.4 (docstring), 4.4 item 4, 5.3, 7 (`adaptive-iptw.md`, `evidence.md`, `references.md`), 9 (Q1, Q6 removed) | n/a |
| 2 (major) natural-course `truncation_curve` refusal | adopted: the new rule and the `truncation_axis` change are dropped; tests pin the shipped refusal, a `par`/`paf` witness, and a flat complete-data `ey_obs` curve | 1 (refusal table), 3.4, 4.4 item 6, 7 (`scope-and-refusals.md`) | n/a |
| 3 (major) `adaptive-iptw-repeats` sizing | adopted: R from the 2,000-draw gate replicates by the arm-pooled rule with the joint bootstrap covariance (`rows/X81/proto/repeats_sizing.py`): R = 8,400, budget 28 CPU-h; the 400-draw pilot is a paired check on the gate's frames; the 1.00-1.04 reading on the 1.02 cells is declared expected | 5 (intro), 5.1 (table, sizing, pilot, red-cell reading, budget, where it runs), 9 (Q2 removed) | n/a |
| 4 (minor) reduced regression seed under repeats | adopted | 2.3, 3.3 (seeds), 4.3 item 2, 7 (`adaptive-iptw.md` PR 3) | n/a |
| 5 (minor) counter has no `only=` | adopted: `only=` added to `FitCounter.cross` and `count_cross_fit` | 3.1 | n/a |
| 6 (minor) part (a) source wording | adopted | 2.3 | n/a |
| 7 (minor) Q1 rewrites the acceptance line | adopted: the reading is recorded and Q1 is a decision for Eric; no PR rewords the line | Summary, 5.3, 9 Q1 | n/a |
| 8 (minor) `rm_cf_d__untargeted` power | adopted: exact-law untargeted bias 0.899 SD from the gate design machinery, power 1.000 at R = 800; the design test recomputes it on a cross-fitted spec | 5.2 | n/a |
| 9 (minor) docs list misses source findings | adopted | 7 | n/a |
| 10 (nit) 0.926, not 0.94 | adopted | 5.2 | n/a |
| 11 (nit) repeated rows' kinds | adopted | 3.3 | n/a |

`rows/X81/sources.md` is folded in: section 0 cites it as the first-hand read and states the p. 6
remark as a sufficient condition after Theorem 1, 2.4 no longer attributes every point to Lemma 2,
section 2 cites the confirmed minus sign, and the rev 1 Q6 source request is removed.
