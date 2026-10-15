# X22 plan review, rev 3 (Part I, and Part II `[rev 3]` lines)

**Verdict: amend then implement.** The amendments are text and procedure changes. None needs new
theory or a new study, and none reopens an accepted decision.

| severity | count |
| --- | ---: |
| blocker | 2 |
| major | 4 |
| minor | 8 |
| nit | 2 |

Reviewed against `cleverly-tmle` `92671c64` (branch `claude/project-thread-l5rmbi`, equal to
`origin/main`), `origin/claude/project-thread-7ib1e3` (X33), `origin/claude/project-thread-3qebl2`
(RM42a) and `origin/claude/project-thread-lw2yu2` (X16). Scratch scripts cited below are in
`/tmp/claude-0/x22-review/`. Every run used `.venv/bin/python` (Python 3.13, SciPy 1.18.1).

---

## 1. Verified plan claims

| claim (plan locator) | result | evidence |
| --- | --- | --- |
| Screen correction: the δ-formula is exact for `fluctuation="linear"` only; logistic uses `Q*` (R3 row 2, I-2.6.2) | **confirmed** | hand computation `exact_law.py`, output `k=Z Y in [0,1]: ['-0.0133333', '-0.0138815', '-0.0133333', '-0.0138815']` (linear, logistic, δ-formula, `Q*`-formula). The `Q*` identity is exact for any score-solving `Q*`: `E[g_0/ḡ (Q_0 − Q*)] = 0` gives `error = E[(1 − g_0/ḡ)(Q* − Q_0)]`; the linear update `ε/ḡ` is `Wg`-measurable and is annihilated, the logistic one is not |
| −0.0138815 and −1/75 reproduce through `cleverly` at `92671c64` | **confirmed, only with `q_bounds=(0, 1)`** | `cleverly_law.py` (TMLE, `cross_fit=False`, `g` stub on `W1`): `Z` → `ey1 error -0.0138815`; `Z x linear` → `-0.0133333`; `W1` → `0.0000000`. With the default scaler: `Z auto` → `-0.0069586`, `Z auto linear` → `-0.0080000` (finding 5) |
| vanishing controls (`k = W1`, `g = g_0`) give 0 | confirmed | `exact_law.py`: `k=W1 ... ['0.0000000', '0.0000000', ...]`, `g=g0 ... ['0.0000000', ...]` |
| case table and `R2` split (I-2.6.2) | confirmed | algebra checked; `E[1 − g_0/ḡ | Wg] = 0` since `E[g_0 | Wg] = ḡ` |
| (h) restriction keeps the shipped EIF valid | confirmed (reviewer's argument) | the restriction acts on `g` only; the EIF `D_Y + D_W` has no `g`-tangent component, so it stays in the restricted tangent space and stays efficient |
| DRTMLE H1 needs `1/ḡ − 1/g_0` a function of `Q̄_0` (`theorem.md:462`, `527-537`) | confirmed, locators approximate | heading at `:462`; the condition at `:516`; case table `:527-540` |
| coverage-bound values (I-1.2 table) | one-column values confirmed; the two-arm column **is not a bound for the mean group** (finding 2) | `bound.log`: `500 c=0.161 one=0.9470 sqrt2=0.9440`, `1000 ... 0.9476 0.9452`, `22026 ... 0.9489 0.9477` |
| committed-row replay exits 1 on main (1.15e-10, 6.5e-12) | confirmed | `replay --studies canonical-tmle known-treatment-mechanism known-treatment-mechanism-drtmle --replicates 1`: `exit 1`; `2.7755575615628914e-17`, `1.1530554289151951e-10`, `6.549677467049264e-12` |
| SDR and IPSI fit no fluctuation; they refuse `alpha`, `max_iter`, `tol` | confirmed | `methods.py:1094-1103`, `:1179`; `estimator.py:215`, `:4452` |
| the only fluctuation solves are `solve_submodel` → `solve_fluctuation`/`solve_one_step`, `msm.py:694`, `sequential.py:1957` | confirmed | `grep "solve_submodel(\|solve_fluctuation(\|solve_one_step("` lists `targeting.py:442, 454, 644, 662, 843, 858, 1703, 1753, 1786, 1872, 1898, 2200, 2802, 2845`, `tmle.py:4310`, `ctmle.py:2116`, `msm.py:694`, `sequential.py:1957` |
| OVB guard refuses every collaborative fit at main | confirmed | `omitted_variable.py:346-358` returns a refusal on both branches |
| `methods.py` anchors (`Targeting` 266-324, `ModelSpec` 114-178, `CollaborativeTMLEMethod` 798-895, `SHORTCUTS` 491, `_LONGITUDINAL_POINT_ONLY` 547-564, `estimator_kwargs` 699/735) | confirmed | printed at each line |
| `targeting.py` anchors (`TargetingSpec` 263-278, `solve_submodel` 417-467, 545, 672, 778, 843, 858, 1451, 2137, 2639, the call sites) | confirmed | printed at each line |
| `tmle.py:4032, 4053, 4141, 4189, 4221, 4289` are solve sites | partly | they are `_solve_rows` calls and `targeting_spec()` arguments; the one direct `solve_submodel` call is `tmle.py:4310` (nit 2) |
| `_nuisance.py` mechanism sites (1275-1284, 1324-1338, 1560, 1667-1692, 1701) | confirmed | printed |
| `ctmle.py` anchors (382-412, 894-946, 1076, 1156-1232, 2003-2012, 2116, 2251/2263, 2327/2372-2377, 2385-2446, 2461/2470, 2934-2936) | confirmed | printed |
| `study.py` anchors (391, 474-488, 512, 558, 2536, 2755, 2813-2840, 3091, 3518, 3552) | confirmed | printed |
| longitudinal anchors (`sequential.py:1881, 1957, 2135, 2228, 2624, 2695`; `estimator.py:2471, 2602-2611, 2620, 3256, 4158, 4231, 4235, 4452, 4455, 4855`; `data.py:291`) | confirmed | printed |
| `iterative.py` and `one_step.py` anchors (76-83, 93-119, 287, 484, 563-598, 705-771; 103-136) | confirmed | printed |
| `score.py` anchors (98, 534, 587, 705-719) | confirmed | printed |
| `replay_committed.py` 244 lines, CLI from 216 | confirmed | `wc -l`; `def main` at `:216`. It compares `REPLAYED = ("estimate", "std_error")` only |
| #302 comparator-pending registry exists | confirmed | `tests/unit/test_comparator_pending.py`; `method-benchmarking.md:309-327`; `PENDING_LABEL` at `document.py:601` |
| comparator images exist | confirmed | `tests/canonical/tmle3/`, `drtmle/`, `ctmle_selector/` each hold a `Dockerfile` |
| `ctmle` 0.1.2 has `Wg=` and `patience=`; counter transcription | confirmed | `_x16_ctmle_src/ctmle_discrete.R:85-86`; `functions_discrete.R:627-645` matches I-2.7 |
| RM42a `Refusal` API (a non-`INVALID_DECLARATION` code needs `alternative=`) | confirmed | `_refusal.py:92-99` on `3qebl2`; RM42a not merged on main |
| "39 studies, every registered study that runs a fluctuation" (I-3.1) | **refuted** | 69 registered, 30 not listed (finding 3) |
| X22 roadmap section `:830-858` | **refuted** | the X22 section ends before `### X21` at about `:852` (minor 3) |

---

## 2. Findings

### Finding 1. Blocker. The A/B replay and the hex pins can compare the branch with itself

**Evidence.** The venv installs `cleverly` editable through `_editable_impl_cleverly.pth`, which
adds `/home/claude/cleverly-tmle/src` to `sys.path`. From any other directory the import resolves
there: `cd /tmp && .venv/bin/python -c "import cleverly; print(cleverly.__file__)"` printed
`/home/claude/cleverly-tmle/src/cleverly/__init__.py`. A `git worktree` checks out `src/` under
the worktree, not at its root, so `python -m tests.canonical.replay_committed replay --write A`
run from the worktree imports the worktree's `tests` and the **main checkout's** `cleverly`. I-3.1
says "`git worktree add` at the base, `replay --write A`". Whenever A is written after any code
change, A and B run the same source and `compare A B --rtol 0` exits 0 for the wrong reason.

That case is not hypothetical. I-3.1 writes A "once" in G1, but G13 merges `origin/main` again, and
I-6 Q8 expects RM42a and X16 to land first. If main moves, A must be rewritten at the new base,
from a worktree, after the X22 code exists. The hex pins (`_x22_baseline_pins.py`) have the same
dependency: R1 says "pins after each merge".

**Remediation.**

1. Run every base side with `PYTHONPATH=<worktree>/src:<worktree>`.
2. Make the tool refuse a wrong import. `replay --write` records `cleverly.__file__`, the
   `git rev-parse HEAD` of the tree that holds it, and `git diff --quiet` of that tree in a
   `meta.json`. `compare` exits 2 when the two `meta.json` files name the same source tree and
   commit, unless `--same-source` declares an A/A run.
3. Add an A/A control: write A twice at the base with `--jobs 4` and the declared thread pins
   (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`), and require `compare --rtol 0` to exit 0. It
   shows that the same-machine gate is deterministic.
4. Write the same `meta.json` for the hex pins, and re-pin the base after every merge of
   `origin/main` with the import check of item 2.
5. Add a G1 closing test that `compare` refuses two directories from one source.

### Finding 2. Blocker. The two-arm column of the coverage-bound table is not a bound for the mean group

**Evidence.** I-2.1 gives a `"mean"` column with unit weights the **full** curve
`span·(w h (Y − Q*) + Q*_a(W) − P_n Q*_a)`, so its threshold is `c·sd_j/√n_u` with `sd_j` the SD
of the full arm curve. The residual `r_j = P_n S_j` is the score part only. For an ATE,
`|r_1 − r_0| ≤ c(se_1 + se_0)`, and `se_1 + se_0` is not bounded by `√2·se_ATE`, because the two
arm curves share the `Q*_a(W)` terms and the ATE curve cancels them. I-1.2 claims `√2 c` for "two
arm columns with disjoint support"; the score parts have disjoint support, the thresholds do not.

Numeric check (`bound.log`): `W ~ N(0,1)`, `A ~ Bern(0.5)`, `Y = W + A + 0.1 ε`, true `Q`, 2,000,000
draws. Output: `full-curve ratio (sd1+sd0)/sd_ate = 10.09 ; worst-case b at c=0.1: 1.009 ; coverage bound 0.8277`.
The table states 0.9477 for that `c`. The docs would ship the table (I-4,
`point-treatment-tmle.md` "rows for (a), (b) with the I-1.2 table and contrasts").

**Remediation.** Keep the one-column column, which is right for a single arm mean (its curve is
the full curve). Replace the contrast column with the statement
`b ≤ c·Σ_j |g_j| se_j / se_contrast`, which the fit can compute, and say that it has no a priori
value. The realised line of I-2.4 already reports the exact `b`; make it the only contrast claim.
Add a test on a prognostic law where `(se_1 + se_0)/se_ATE > 3`, so the docs claim is pinned
against the counterexample.

### Finding 3. Major. The A/B replay list omits 30 registered studies that run a fluctuation

**Evidence.** The registry holds 69 studies; I-3.1 lists 39 as "every registered study that runs a
fluctuation or a C-TMLE path". The 30 unlisted studies all have `draw_and_fit`, and most run a
path that X22 touches: `weighted-ltmle`, `weighted-ltmle-crossfit`, `canonical-categorical-ltmle`
(and `-crossfit`), `canonical-ltmle-survival-crossfit`, `canonical-ltmle-competing-crossfit`,
`cross-fitted-longitudinal-msm`, `few-cluster-cross-fitted-ltmle`,
`point-treatment-survival-crossfit`, `point-treatment-survival-policies`,
`canonical-stratified-drtmle`, `drtmle-one-wrong`, `multi-arm-mar-drtmle`,
`canonical-multi-arm-ctmle-oat`, `ctmle-oat-per-arm-strata-missing`, `clustered-unequal-cvtmle`,
`fold-evaluated-cvtmle`, `learned-rule-cvtmle` (and `-boundary`),
`stacked-mar-arm-indexed-cvtmle`, `stacked-mar-natural-course-cvtmle`, `learned-weighted-tmle`,
`mar-attributable-tmle`, `mar-natural-course-tmle`, `clustered-few-cluster-tmle`,
`canonical-stratified-incremental-msm`, `omitted-variable-bound-se` (the OVB composition of
I-2.6.4), `full-refit-bootstrap-and-derived-contrasts`, `default-simultaneous-bands`,
`calibration-slope-warning`.

They are cheap. One replicate of all 30, one thread:
`replay --studies <the 30> --replicates 1` gave `exit 1 elapsed 32s` (exit 1 is the known
committed-row drift; the largest gap was `learned-rule-cvtmle: 1.7408297026122455e-13`). The plan
measured 255.7 s for its 39.

**Remediation.** Build the list in the tool: every registered record whose runner has
`draw_and_fit`, minus a declared exclusion list with a reason per entry. Re-measure one side at 20
replicates and restate the budget row (expected about +15 per cent from the 1-replicate ratio
32 s / 255.7 s).

### Finding 4. Major. The outer exits of the alternating engines still read `tol`, so (b) and (c) compose there without a stated behaviour

**Evidence.** I-1.3 marks DRTMLE and point IPSI "yes" for (a)-(c) and says "reduction exits keep
`tol`". Those exits test the **outcome** equation on the relative ruler:

- DRTMLE: `targeting.py:2005`,
  `_solved(fluctuation.relative_score_norm, fluctuation.score_norm, spec.tol, negligible)`, with
  `negligible = _NEGLIGIBLE / n` and `_NEGLIGIBLE = 1e-3` (`:161`). The same test is at `:2123`,
  `:2374`.
- point IPSI: `targeting.py:877`, `if max(fluctuation.relative_score_norm, settled_score) <= spec.tol: break`.

Under `step_bound=` or `algorithm="one_step"` with `stopping="sample_size"` or `"scaled_var"`, the
outcome solve stops at an absolute residual up to `1/(n_u·span)` or `c·sd/√n_u`, which exceeds
both `1e-10` relative and `1e-3/n` absolute. The outer loop then cannot exit at `"tolerance"`. It
exits at `"stall"` or `"cap"` (`DEFAULT_MAX_OUTER = 50`) and can report a failure for a fit that met
its declared rule, or keep re-solving an equation the declared rule already accepts. The MSM
projection exit (`:651`, `shift <= spec.tol` on `β`) is not affected. G3b's closing test checks only
the missing-context `ValueError`.

**Remediation.** Choose one per engine and state it in I-1.3:

1. Outer exits read the outcome equation through the declared rule (`fluctuation.converged`
   under the rule, or the recorded `thresholds`). The other equations keep `tol`.
2. Or refuse (b) and (c) on DRTMLE, the point IPSI mechanism path and the missing-outcome
   reduction, with an `IMPLEMENTATION_GAP` code and a roadmap id.

Add a closing test per engine: a DRTMLE fit and a point IPSI fit with
`step_bound=0.01, stopping="sample_size"` end with `exit_reason == "tolerance"` (option 1) or
raise the pinned refusal (option 2).

### Finding 5. Major. The (h) witness, as specified, cannot meet its own assertions

**Evidence.**

1. `OracleOutcome` (`tests/conftest.py:409`) is documented as "Only valid for a binary outcome".
   The I-2.6.2 law has a continuous `Y = Q̄_0(A, W1)` in `[0.2, 0.7]`. The default scaler widens the
   observed range by 10 per cent (`OutcomeScaler.from_outcome`, `utils/bounds.py`), so the oracle's
   raw predictions are read on the wrong scale. Measured through `cleverly` (`cleverly_law.py`):
   default scaler, linear → `-0.0080000`, logistic → `-0.0069586`, against `-0.0133333` and
   `-0.0138815` with `q_bounds=(0, 1)`. The linear witness "equals `P_0[(1 − g_0/ḡ) δ k]` to 1e-10"
   fails.
2. "A saturated logistic mechanism on `W1` (gives `ḡ` exactly)" is not exact. On the 1,024-row
   law, `LogisticRegression(penalty=None)` gave `max |g_n - gbar| = 2.122e-06`; with
   `tol=1e-12, max_iter=10000`, `3.984e-10`; the default `C=1`, `1.964e-03` (`lr.log`). Each 1e-10
   assertion that uses the exact `ḡ` fails at these errors, and vanishing control 1 becomes
   `E[(1 − ḡ/g_n) f(W1)] ≠ 0`.
3. The mutation control needs a mechanism whose output depends on the columns it receives. A stub
   that reads `W1` by position would return `ḡ` under the mutation too, and the control would pass
   for the wrong reason.

**Remediation.** Pin `q_bounds=(0, 1)` (or use `OracleOutcomeContinuous` with the declared
scaler), and use a saturated cell-mean classifier: it returns, for each distinct design row it
receives, the training mean of `A` in that cell. It gives `ḡ` exactly on `Wg = {W1}` and `g_0`
exactly on `{W1, Z}`, so the witness is exact and the mutation (error → 0) is detected. Keep the
1e-10 tolerance.

### Finding 6. Major. The pinned (h) text states consistency under the restriction alone

**Evidence.** I-2.6.3: "The fit is consistent when the restriction holds or when the outcome
regression is consistent." The restriction is a property of the law. The first branch also needs
the mechanism fitted on `{Wg}` to be consistent for `ḡ`; with a misspecified mechanism on `Wg` and a
wrong outcome regression the restriction holds and the fit is inconsistent. The second branch names
a fitted nuisance, so the sentence mixes a model restriction with a nuisance property. This is a
pinned claim that every estimator on the design prints.

**Remediation.** Pin: "The fit is consistent when the treatment mechanism fitted on {Wg} is
consistent, which needs the restriction, or when the outcome regression is consistent." The other
sentences are correct. If the X33 (e) text is meant to match, give it the same correction ("when
the restriction holds and the outcome regressions are consistent, or ... the mechanisms").

### Minor 1. The stop context on C-TMLE and retarget paths

C-TMLE candidates solve on training rows (`ctmle.py:2116`, `self.scaled[rows]`), so they need
`stop.restrict(rows)`, not "as `TMLE`" (I-1.3). Every retarget goes through
`TMLE._retarget_detailed` (`tmle.py:3453`): the fit (`:1676`), `retarget` (`:3440`), the repeats
path (`:4768`), the truncation curve (`positivity.py:1647`) and derived sensitivity
(`_derived.py:35`). Name `_retarget_detailed` as the builder site, and add a G3b closing test that a
truncation curve and a bootstrap run under `stopping="scaled_var"`.

### Minor 2. One (c) mutation control cannot fail

`bounds=(-delta, delta)`: along `d = s/‖s‖` the quasi-loss is convex in `t` with derivative
`−s·d = −‖s‖ < 0` at `t = 0`, so its minimiser lies in `(0, δ]` for either lower bound. Replace it
with a control that moves `t*`, for example `xatol=1e-3` or an upper bound of `2δ`.

### Minor 3. Roadmap and docs locators

- `docs/roadmap.md` X22 runs from `:830` to the line before `### X21` (about `:852`). The plan's
  `:830-858` would delete the X21 heading and intro.
- `docs/technical-reference/method-evidence/point-treatment-survival.md:250` links
  `roadmap.md#x22-targeting-and-fitting-options` "part (h)", which is the roadmap's node-bounds
  part. It must point to X33 (plan part (i)), not to any X22 text. Name the page in I-4. The grep
  `grep -rn -i "x22\b\|#x22-"` over `docs`, `tests`, `src` found only `roadmap.md:215`, `:830` and
  this page.

### Minor 4. R-abc4 codes, and the reverse merge order with X14

Under RM42a, `IMPLEMENTATION_GAP` needs `alternative=` (`_refusal.py:97-99`). R-abc4 gives an
alternative only for (c). Give (a) and (b) one too, or `NO_ALTERNATIVE`. If X22 lands before X14,
X14 must add the refusal itself; record that hand-off in TRACKER and in the X14 plan.

### Minor 5. No test ties the fixture pending label to the registry

#302 asserts its label through `tests/unit/test_method_evidence.py`. I-3.3 tests the fixture
state, but nothing checks that `evidence.md` and `technical-reference/index.md` carry "exact
tests, with comparator runs pending" exactly for the pending fixtures. Add that assertion, and a
control that a present fixture's row does not carry it.

### Minor 6. The DRTMLE result line overstates

"when the restriction fails, the mechanism-branch condition of the DR-TMLE theorem fails" is too
strong. The mechanism-wrong rows of `theorem.md:527-540` still include H2 and negligible bias,
under which the interval can hold. Pin: "when the restriction fails, the treatment mechanism is
inconsistent, and the mechanism-wrong rows of the one-wrong table in
docs/technical-reference/dr-tmle/theorem.md decide the interval."

### Minor 7. X33 collisions not listed

The X33 branch also edits `estimator.py` `_run_recursion` (hunks at `2506-2526`), the LTMLE and SDR
`__init__` (`4016-4145`, `4178`) and `sequential.py` `fit_mechanism` and `outcome_design`. G4 edits
the recursion dict and the `__init__` keywords. Add them to the I-2.0 collision list.

### Minor 8. Replay budget after finding 3

The budget row (9 sides, 5-5.5 CPU-h) must be restated after the list grows. G5, G11 and G12 do
not touch a default path, so B sides after G3b, G4, G6, G7, G8, G9b, G10 and G13 stay sufficient.

### Nit 1. Table entry

n_u = 500, two-arm column: `0.9441` should read `0.9440` (`0.9440468768155377`). The column is
replaced by finding 2 anyway.

### Nit 2. `tmle.py` call-site list

`tmle.py:4032, 4053, 4141, 4189, 4221, 4289` are `_solve_rows` calls and `targeting_spec()`
arguments. The direct `solve_submodel` call is `tmle.py:4310`.

---

## 3. Checks with no finding

| check | result |
| --- | --- |
| 3. engines | every solve site on main is in I-1.3 (grep in section 1). SDR and IPSI refusals verified. Repeated outcomes, long panels, cross-fitting, MSM and competing risks go through `fit_regimen`/`_fluctuate_node` or `msm.py:694`. CV-TMLE goes through `_solve_rows`/`_solve_by_fold`. The composition gap is finding 4 |
| 4. byte identity by construction | the dispatch rule leaves every old body unchanged; new `Fluctuation`, `TargetingSpec` and `Identification` fields default to old behaviour and are not hashed in study provenance. The procedure gap is finding 1 |
| 5. vanishing components | (a), (b), (f), (g) and (h) each have a nonzero witness and mutation controls; the gaps are findings 5 and minor 2 |
| 6. pending fixtures | absent JSON plus reason plus script hash is a check, not a skip; a present JSON under `pending` fails; the self-test mutates a value. It matches #302. Gap: minor 5 |
| 7. commit groups | ordering holds (G3a before G3b, G4, G6; G6 before G7, whose oscillating walk needs a fixed step; G9a before G9b; G11 after the parity code). Each group fits one agent. RM42a fallback (I-2.8) is workable |
| Part II `[rev 3]` lines | consistent with Part I; the replay notes inherit finding 1 and finding 3 |

---

## 4. Open questions

| # | answer |
| --- | --- |
| 1 | Review only (accepted choice). The text is right after finding 6 and minor 6; the witness is right after finding 5 |
| 2 | Agree: no registered study. The witnesses are exact-law and pin the term in both directions. Note that the restriction acts on the observed law, so it is testable: an optional diagnostic that compares the cross-validated loss of `g` on `Wg` with `g` on `adjustment` would warn on case B. Not required for acceptance |
| 3 | Agree: pending in the merge PR, with minor 5 |
| 4 | Agree: refuse, with minor 4 (both merge orders) |
| 5 | Keep D4. It does not rescue finding 2, which concerns the mean group's full curve |
| 6 | Agree: kind `"diagnostic"`; it exists for rows that cannot fail (`score.py:506`, `:759`) |
| 7 | Agree: add the new column to `Wg`. `with_extra_covariate` serves refute's noise columns and simulated confounders, and a simulated confounder belongs in the mechanism |
| 8 | Agree: RM42a and X16 first. Re-pin and rewrite A at the new base under finding 1 |
| 9 | Agree: X22 first; X33 resolves the collisions, including minor 7 |
