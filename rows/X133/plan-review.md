# X133 plan review

**Verdict: amend then implement.** The fold rule is a valid test and I found no input that breaks it, so
no end condition of section 2a.4 is met. Five gaps must be closed in the plan before code starts: one
step of the TMLE argument is false for the default fluctuation, the level proof leaves out the error of
`Σ̂`, the default dictionary can make that error very large, the level cells never test that dictionary,
and the study law as written is refused by the library.

Plan read: rev 1, plans commit `efd9870a`. Code: cleverly-tmle `eccc61e2`.
Findings: 0 blockers, 5 majors, 9 minors, 2 nits.

Scratch scripts are cited as `/tmp/x133review/<name>.py`. That folder is not durable, so each finding also
gives the law. "Python" is `/home/user/cleverly-tmle/.venv/bin/python`, with one BLAS thread. In my tables
"fold tail" is the share of draws in which fold 1 rejects on its own, `|T_1| > δ·SE + z_{α/(2K)}·ŝ_1`, counting both signs.

## Verified plan claims

| claim | verdict |
| --- | --- |
| Every cited `file:line` (assessment, `_learner_refusals`, `composite`, `base`, `bases`, `_nuisance`, `crossfit`, `docs_map`, exposure ranking, `validation-methods.md`) | present, within a few lines. `crossfit.py` is in `src/cleverly/learners/`; `Folds` is at :400 and `assignment` at :419 |
| `composite_mechanism` equals the shipped denominator bit for bit without a missing treatment | true (`composite.py:232` docstring) |
| the calibrated variance propensity does not enter `p̂` | true: targeting reads the raw bounded fit (`_propensity_calibration.py:1-9`) |
| "outcome scaler learned from the whole sample: untouched" (2a.2) | **false**, finding 5 |
| known propensity gives `p̂ = p` | true: a bound that would move a known value is refused (`tmle.py`, "If a bound pair would move a known value") |
| fold assignment does not depend on the data | true: every fit uses `stratify_folds="none"` (`tmle.py:9880`) |
| first draw equals a `repeats=1` fit at its seed (W6) | testable: `RepeatFit.seed` is recorded |
| refusal codes fit `_refusal.py` | yes, but gap rows lack alternatives, finding 9 |
| remainder and sign in 2.1 | correct. `E[b̂ + e p̂(b − b̂)] − E[b] = E[(p̂ − p)(b − b̂)e]`, and `T` estimates its negative |
| LMR sign erratum | correct. `m.tex:686` adds `IF33`; `m.tex:841` and `:1504` carry `(−1)^j`. The same display also prints the factor `(n−2)!/n!` for a triple sum, where `(n−3)!/n!` is needed |
| order 3 suffices for `H0,CS` | correct: Thm. 3.1 bias `L_b L_p k log k/n`, Thm. 3.2 level, under `k log k = o(n)` |
| Prop. 3.1, Thm. 3.1, Thm. 3.2, eq. (1.5), eq. (3.7), Remark 5.1, sec. 5 order `k ≲ n/(log n)²` | locators correct |
| 1904.04276: `H0,CS` implies `H0,k`; no guarantee for unknown `Σ_k` | correct (`n.tex:987`, `:1174`) |
| closed form and jackknife | `python pilot.py exact`: brute −0.03876683116, 0.07886785491; closed form equal to 1e-15 |
| rare-treatment level cells | `python pilot.py level 13 15`: 0.0296 and 0.0161; 0.0243 and 0.0138. As in the plan |
| power cells | `python pilot.py power 5 6`: bias 3.64, coverage 0.01, CS 4.65, threshold 1.90, rejects 1. `power 9 10`: 3.58, 0.03, 5.14, 2.10, rejects 1. As in the plan |
| coverage left by a bias of 0.5, 0.75, 1 SE | 0.921, 0.883, 0.830. Correct |
| expected-shortfall value 2.338, smaller than `z_{α/(2K)}` from `K = 3` | 2.3378; `z` is 2.241, 2.394, 2.576, 2.807 at `K = 2, 3, 5, 10`. Correct |
| sizing | `size.py`: L1 passes with at most 122, probability 0.986 at 0.0125; L2 with 17 (0.990 at 0.0012) and 42. Correct |

**Scope gate 2.** The arm combination is met. The fold combination is met once finding 2 is written into the
proof. The TMLE question is met only with the repair in finding 1.

## Findings

### 1. Major: the inequality in 2.2 is false for the default pooled fluctuation

The plan bounds `|rem_v*|` by `C'·CS_v + O_P(n^{-1/2})‖p̂_v − p‖`. That uses `|ε| ≲ ‖b̂_v − b‖` for the same
fold. Under `targeting_scheme="pooled"`, the default, `ε` is fitted on all folds, so it carries the outcome
error of every other fold. The right bound is `max_u‖b̂_u − b‖ · ‖p̂_v − p‖`.

Evidence: `python pooled.py`. Two folds, `g = 0.5`, `b = 0`, a linear fluctuation on 4 million rows. Fold 1 has only an
outcome error (0.5), fold 2 only a propensity error (`p̂ = 3`, truth 2). Output: `eps -0.077`,
`CS_v [0.0, 0.0]`, targeted remainder per fold `[0, 0.1159]`, TMLE bias `0.0569`. Both initial
products are zero and the TMLE is biased. So "the condition that makes the TMLE's remainder negligible is
the condition on the initial product" does not hold for `Σ_v w_v CS_v`.

The test survives, because `Σ_v w_v CS_v ≤ max_u‖b̂_u − b‖ · max_v‖p̂_v − p‖`: a rejection still falsifies
the product-rate condition.

Remediation: state the TMLE's sufficient condition with the two maxima over folds (and over arms when one
coefficient serves several arms). Keep `H0(δ)` as it is, and add the one-line implication above. State in the docs that
`Σ_v w_v CS_v` small does not by itself bound a pooled TMLE's remainder.

### 2. Major: the proof in 2.4 leaves out the error of `Σ̂`

"Under `H0(δ)` the centring terms add to at most `δ·SE`" is false as stated. The centring term is
`E[T_v | train_v] = β_b'(2M − MΣM)β_p` with `M = Σ̂⁻¹`, not the projection. It equals the projection
times `I − E²`, with `E = Σ^{1/2}(M − Σ⁻¹)Σ^{1/2}`. Its absolute value is at most `CS_v` only when `‖E‖ ≤ √2`, that is
when the smallest eigenvalue of `Σ^{-1/2}Σ̂Σ^{-1/2}` is at least about 0.41. With one treated training row where
five are expected, `I − E²` is −15. Finding 3 shows this in simulation.

Asymptotically the gap is harmless: for a fixed vector the bias is of order `CS·k/n = O(k n^{-3/2})`, below
`ŝ_v`, whose order is at least `√k/n`.

Remediation: add this step to the proof, with Thm. 3.1 as the source. State the `‖E‖ ≤ √2` condition,
and use it to design the dictionary check of finding 3. Also state that normality at the boundary for fixed `k` needs
`Var(Y | R = 1, W)` bounded away from zero: with a near-deterministic outcome the linear part loses its
`Y` noise and can fall to the order of the degenerate part.

### 3. Major: the default dictionary admits columns with almost no rows of the arm

The budget counts arms, not rows per column. A collinearity tolerance of 1e-8 does not catch a column that
is supported by a few treated rows. Two ordinary inputs, both within the plan's budget:

**Poor overlap.** `python garb.py`: `n = 5,000`, two folds, one uniform covariate, `g = expit(−5 W)`, so 340 treated rows
per fold and 9.6 columns on average. Median condition number of `Σ̂` 8,280; `|T|/SE` above 5 in 42% of draws,
with 90th percentile 1.7e5; `ŝ/SE` above 5 in 49%. The reported projected bias has no meaning and the
test cannot reject.

**A rare category.** `python attack.py`, a binary covariate, linear columns, `δ = 0.75`, law exactly at
the null boundary, outcome noise SD 0.05 in the rare level and 1 elsewhere:

| rows in the rare level | treated share there | n | folds | nominal per fold | fold tail | combined rule |
| --- | --- | --- | --- | --- | --- | --- |
| 2% | 0.2 | 5,000 | 2 | 0.0125 | 0.0378 | 0.0002 |
| 2% | 0.2 | 5,000 | 10 | 0.0025 | 0.0120 | 0 |
| 0.2% | 0.2 | 50,000 | 2 | 0.0125 | 0.0537 | 0 |
| 2% | 0.1 | 5,000 | 2 | 0.0125 | 0.0287 | 0 |
| 6% | 0.2 | 5,000 | 2 | 0.0125 | 0.0195 | 0.0002 |
| 10% | 0.2 | 5,000 | 2 | 0.0125 | 0.0087 | 0 |
| 2%, noise SD 1 | 0.2 | 5,000 | 2 | 0.0125 | 0.0023 | 0.0002 |

In the fourth row the first percentile of the combined `T/SE` is −14.4 where the truth is 0.75. The combined rule stays far below
0.05 in every law I tried; the largest rate was 0.0037, under poor overlap with errors linear in `W`. But the plan's
sentence "the raw jackknife stays below or near nominal everywhere tried" does not extend to these inputs.

Remediation: choose columns from the training rows with a support check, and refuse or drop what fails it. A
workable form: for each arm, the largest leverage `z_i'Σ̂⁻¹z_i / n_train` among its training rows must be at most a small
constant (a dummy with `r` treated rows has leverage about `1/r`; the table suggests `r` of 50 or more). Pool or drop the column with
the highest leverage until it passes. Apply the same check to a user `basis=` and raise when it fails. Add a
unit test on both laws above that fails without the check.

### 4. Major: the level cells do not test the shipped dictionary, and the known hard input is not gated

L1 to L5 use a user dictionary of two or three columns (`1`, `h`, and the second function for the ATE). With
`k/m` near 0.001 the error of `Σ̂` and the degenerate part are both negligible. The cells therefore check a
nearly linear statistic. No gated cell reads the default dictionary at the null boundary: N1 is deep inside the null and P1
is a power cell. For the same reason D1's three variants will show almost no difference.

The plan says the fold-tail gates "are the real test of the level", then exempts L5, where its own pilot reads 0.0161 against a nominal
0.0125. At that rate the L1 gate would pass with probability 0.29 (`size.py`). The red-cell section says nothing about a fold tail that is
reported above nominal.

Remediation: (a) add a boundary cell that uses the default dictionary. It is feasible: a function linear in `W1` lies in a cubic
spline span, so the equality still holds up to the clipping at the training range. (b) Add a boundary cell with a rare category, after finding 3
is fixed. (c) Declare before the run how a fold tail above nominal in L5 is read, for example "the level claim rests on the combined
rule there, and the docs give the fold tail". (d) Run D1 on the default-dictionary cell, where the variants can differ.

### 5. Major: the study law is refused by the library, and one route in 2a.2 is wrong

The plan's law has a normal outcome and says the outcome scaler is "two order statistics of `Y`; same dependence
the fit's own analysis ignores". A cross-fitted fit of a continuous outcome without a declared `q_bounds` is refused before any
learner is fitted (`tmle.py:6613`, `docs/technical-reference/cv-tmle.md:458`). My first run of the law raised
"a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds". Section 5 names no
bounds.

With `q_bounds=(-12, 12)` and learners that return predictions on the scaled outcome, the law works. `python law.py`:

| estimand, n, folds | R | reported SE over influence-curve SD | mutated decision (M1) | fold 1 upper tail at 0.0125 | smallest `1/ĝ` |
| --- | --- | --- | --- | --- | --- |
| arm mean, 5,000, 2 | 3,000 | 0.996 | 0.478 | 0.0047 | 1.65 |
| ATE, 5,000, 2 | 2,000 | 1.010 | 0.462 | 0.0045 | 1.65 |

So the boundary law is feasible: `1/ĝ` stays above 1, the ATE's second dictionary function is usable (kurtosis about 9), the
calibrated reported SE is within 1% of the design SE, and M1 and L1 fall in their expected ranges.

Remediation: declare `q_bounds` and the scaled learners in section 5, check in the design test that the reported SE is
within 2% of `SE_n`, and replace the 2a.2 row by "covered: `q_bounds` is declared, so the scale is fixed".

### 6. Minor: the reason for rejecting quadrature is right in its conclusion, not in its mechanism

`python cov.py` and `cov2.py`: correlation of the two folds' errors, `K = 2`, nearest-neighbour fits.

| n | neighbours | nuisance bias | correlation (MC error) |
| --- | --- | --- | --- |
| 1,000 | 1 | none | 0.008 (0.029) |
| 1,000 | 5 | none | 0.086 (0.029) |
| 1,000 | 40 | none | 0.510 (0.029) |
| 4,000 | 80 | none | 0.601 (0.041) |
| 1,000 | 126 | yes | 0.139 (0.050) |
| 4,000 | 253 | yes | 0.187 (0.071) |

The covariance does reach the order of the variance when noise dominates. It is absent for one neighbour and grows with the
neighbourhood, so the cause is not that neighbouring rows move each other's predictions. When noise dominates, the projected errors of
fold 2's fit are averages of fold 1's noise and the reverse, so the two statistics share the same bilinear terms. In that regime both
projected errors are of order `n^{-1/2}`, far from the boundary. Rewrite the sentence. The union bound stays the right choice, because a
general learner can still make the linear parts dependent at the boundary.

### 7. Minor: a rejection with two folds is about the two-fold fit

The docs plan tells users to refit with `n_folds=2` for power. That fit trains on half the rows, so its nuisance errors are larger than
those of the default ten-fold fit. A rejection there does not falsify the ten-fold interval. Say so in the statement text and the user guide:
report the interval of the fit that was tested.

### 8. Minor: tests the plan does not list

- `tests/unit/test_assessment_contract.py:277` pins the set of diagnostics operations for every family, so it fails until `product_rate` is added.
- `tests/unit/_capability_sweep_support.py:4477` (`sweep_arguments`) must pass a `delta`, because the sweep allows no item to stay deferred.
- Most sweep kinds fit in sample, so the operation refuses there. Name the cross-fitted unweighted kind (`cross_fitted()`) that runs it.
- The "too few rows of arm" refusal depends on the data. The capability row must carry it, or the sweep reports a row that says available and a call that refuses.
- Registration also touches `tests/studies/evidence/registry.py`, `descriptions.py` and `document.py`, `tests/canonical/clause-bindings.csv`,
  `tests/unit/test_method_evidence.py` and `tests/unit/test_study_seed_roots.py`, as `inverse-weight-calibration` does.

### 9. Minor: refusal rows need an alternative

`Refusal` raises `TypeError` for every code except `INVALID_DECLARATION` when no alternative is given (`_refusal.py`, `__post_init__`).
The rows for `riesz_tmle`, `CTMLE`/`DRTMLE`, weights, clusters, the controlled direct effect, continuous treatments and other families name none.
Give each one (`diagnostics.learners()` fits most) or `NO_ALTERNATIVE`. The refusal of `ey_obs` should not say the alias "has another
remainder": the complete-outcome natural-course mean fits no nuisance, and `learners()` already returns `OBSERVED_LAW_NUISANCE_REFUSAL` for it.
The roadmap has no X133 section yet, so it must land in the same PR.

### 10. Minor: doc pages missing from section 7

`docs/technical-reference/nuisance-learners.md` (lists the checks at :542 and points to the calibration test at :621),
`docs/technical-reference/cv-tmle.md` (:38 says the shipped checks "cannot establish the product rate", the natural place for the
pointer), and `docs/technical-reference/method-evidence/index.md` (the toctree at :342, without which the `-W` build fails).

### 11. Minor: the capability declaration

`execution` accepts only `summarize`, `retarget` or `refit` (`test_assessment_contract.py`, `test_capabilities_declare_artifacts_cost_and_replay_semantics`).
"A stored-arrays read" must be `summarize`.

### 12. Minor: L1 to L4 cannot see a missing `K`

At the plan's own fold rates at 0.025 (0.004 to 0.009), a rule that used `z_{α/2}` would still pass the 0.01875 ceiling. Only
W10 catches it. State this in section 5, so that nobody reads the study as evidence for the critical value.

### 13. Minor: the jackknife statement in 2.3

"At most doubles the degenerate part" holds for the second-order part. The third-order degenerate part is inflated about three times. It is of lower order, and the
direction is still conservative. Correct the sentence when Efron and Stein is read.

### 14. Minor: one row of the 2a.3 table is outside the default budget

"Rare treatment, 2,500, 2 folds, 144, k = 7" has budget 6 (`pilot.py level 14 15` prints `budget 6`). Mark it, because the text calls the bold rows the hardest
input for the default rule.

### 15. Nit

LMR print the regularity condition as "Condition W"; `sw` is only its TeX label. The stronger one is "Condition S".

### 16. Nit

In LMR's Condition W the density weight `λ` and the fitted nuisances must also be bounded. 2.3 lists "bounded data" only.

## Checks with no finding

- **Contrast.** The triangle inequality over arms holds, and the linear parts of two arms do not cancel, because their outcome noise comes from disjoint rows.
- **Reported SE.** Its error is `O_P(n^{-1})` with four outcome moments, below `ŝ_v ≥ O(n^{-3/4})` at the boundary.
- **Evaluation rows.** Nothing in 2.5 reads them, apart from the fold size.
- **Plots.** Section 6 answers for every plot and operation; no plot reads the new result, and one operation and one class is the right count.
- **Nuisance standard.** (1) no learner is shipped; (2) nothing reads a learner's class; (3) the study validates the test, with a correct arm, and names
  its kNN fit as information only; (4) the docs point to user-owned validation. All four hold.
- **Comparator.** None is needed.
- **Early challenge.** 2a answers all four questions. Routes it leaves out: a column with few arm rows (finding 3), and curves and exposure rankings, which section 3 covers.

## Open questions

1. **Ship a test whose power needs two folds?** Yes, with the threshold in every report and finding 7's wording.
2. **A stronger rule for ten folds?** Not in this row. Finding 6 shows the dependence is real for smooth fits, so quadrature has no assumption-lean proof.
3. **A default `delta`?** None. Agreed.
4. **The name `product_rate`?** Agreed.

## Remediation (plan rev 2, 2026-12-24)

All 16 findings are adopted; none is rejected.

| finding | sections changed | what changed |
| --- | --- | --- |
| 1 | 2.2 | the TMLE's condition uses maxima over folds and arms; a rejection falsifies it, and the converse is stated as false |
| 2 | 2.4, 2.3, W14 | the proof bounds the centring term with its eigenvalue condition; the outcome-variance condition is stated |
| 3 | 2.5, 1, 2a.2, 2a.3, W9, W13 | a per-arm leverage limit of 0.07 on the fold's scale, for the default and a user dictionary. `pilot_dictionary.py` gives rates with and without it |
| 4 | 5 | L1 and L2 use the default dictionary; L5 is now the hardest input of 2a.3, gated at 24,000 draws, and a red tail has a declared reading; D1 runs on the default dictionary |
| 5 | 5, 2a.2 | `q_bounds`, scaled learners and an SE check are declared; the route row is corrected |
| 6 | 2.4 | the mechanism is the shared bilinear terms, with the review's correlations |
| 7 | 2.4, 3, 9.1 | the statement names the fit that was tested |
| 8 | 4, 5, 6, 1 | the missing tests and registration files; the row-count refusal is in the capability row |
| 9 | 1 | the alternative rule, the `ey_obs` split, the roadmap section in the same PR |
| 10 | 7 | three pages added |
| 11 | 3 | `execution="summarize"` |
| 12 | 5 | stated beside the gates |
| 13 | 2.3 | corrected |
| 14 | 2a.3 | the row is marked; the shipped rule's hardest input is a new row |
| 15, 16 | 2.3 | Condition W, with its bounded density weight and nuisances |

The old L5 (6% treated) is no longer the hardest input: with the default dictionary and the support check its fold tail is 0.0008 to 0.0017.
