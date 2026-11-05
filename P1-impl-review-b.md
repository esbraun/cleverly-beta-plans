# P1 PR-b implementation review (EP learner)

Reviewed: worktree `/home/user/cleverly-tmle-prb`, branch `p1-prb`, diff `00a9c839..2c620c64`
(10 commits), against plan rev 2.4 (3.6, 2.5, 2.6, 4.2, 4.3, 6, amendment rev 2.4),
`P1-sources.md` (EPL, arXiv:2402.01972v2), `P1-progress-b.md` and the repo rules. Study designs were
not reviewed in depth; I checked only that they import and their design tests pass.

## Verdict

**Approve after the majors are fixed.** There are no blockers. The EP arithmetic matches the paper,
and the exact-law witnesses and their mutations are real. The weaknesses are in the end-to-end
witnesses. Three EP-specific uses of the row weights and the CV risk table are unpinned: five
deliberate source mutations survive the EP tests. There is also one silent clamp of a declared
sieve size, and the user guide states the experimental status and the theory inaccurately for the
default configuration.

Counts: blockers 0, majors 5, minors 8.

## What I ran

- `pytest tests/unit/test_ep_exact.py tests/unit/test_ep_contract.py`: 79 passed.
- `pytest tests/unit/test_documentation_api.py tests/unit/test_ep_{cate,crr,assessment}_design.py
  tests/unit/test_conditional_contrast.py`: 347 passed.
- numpydoc `validate` with the `docs/conf.py` checks (GL06, GL07, PR01, PR02, PR04, PR10, RT01) on
  every public object of `cleverly.estimators.ep`, `EPMethod`, `EPMethod.with_overrides`,
  `logistic_newton`, `EffectCurveResult`, `CurveStability`, `CurveDiagnostics.stability` and
  `CurveDiagnostics.score_equations`: no findings.
- `python -m tests.prose`: exit 0, nothing gated.
- An end-to-end EP fit (difference and log ratio, one cosine and one categorical modifier) with every
  `curve.diagnostics` operation (support, calibration, risk_comparison, stability,
  modifier_stability, score_equations) and `summary()`. All ran, and the scores after debiasing were
  about 1e-17.
- Refusals with a `NeverFit` learner: R5, R6, R7 `strata=` and `n_bootstrap` (R1) all refuse with 0
  learner calls.
- Every study and regenerate module imports.
- 14 source mutations of `src/cleverly/estimators/ep.py`, each run against both EP test files. The
  script is at `/tmp/claude-0/-home-user/b1a57f55-acf2-574c-a239-db51ada81161/scratchpad/prb-impl-review/mutate.py`.
  After each run the file was restored and its sha256 checked against
  `476fc8c696a3…` (unchanged). `git status` is clean at `2c620c64`.

| mutation | caught by |
| --- | --- |
| drop `1/Pi` in `_pieces` | `test_missing_outcomes_read_the_observation_weight[difference]` |
| drop `1/g` in `_pieces` (`weight[at] = 1`) | 6 tests (oracle exactness, b - a, TMLE equation, ATE) |
| swap the log-ratio arm increments (CRR direction) | 6 tests (saturated log CRR, gap, missing) |
| clip a projection (`clip=` ignores `target`) | `test_a_projection_is_not_clipped` |
| CV inner refit on all rows (`train = arange(n)`) | `test_flipping_a_fold_leaves_that_folds_curves_unchanged` |
| CV `held = assignment != fold` | the same |
| CV picks the largest size | `test_the_sieve_record` |
| **debias weight drops the row weights** (`weight=weight`, `ep.py:595`) | **nothing** |
| **final stage unweighted** (`np.ones_like(pieces.rows)`, `ep.py:880`) | **nothing** |
| **CV risk unweighted** (`weights[held]` -> `None`, `ep.py:938`) | **nothing** |
| **CV risk evaluated on the training rows** (`held = ~held` before `test_frame`) | **nothing** |
| **CV pseudo-outcomes swapped** (`d_r, d_t`, `ep.py:913`) | **nothing** |

## Correct against the paper (no action)

- **Debiasing.** `debias` (`ep.py:162-231`) is EPL Algorithm 2, Method 1. It is one pooled
  logistic fit of the scaled `Y` with offset `logit mu_n(A, W)` from `shrunk(alpha)`. The weight is
  `Delta w / (g_bounded Pi_bounded)`, set to 0 off the pair and on missing rows. The score after the
  fit is EPL eq (6). Through the declared `q_bounds` it equals Method 3, as plan 2.5 requires.
- **Features.** On the CATE scale the features are `(1{A=t} - 1{A=r}) phi` (App C.1). On the CRR
  scale they are `(1{A in pair} phi, 1{A=t} phi)`. For eq (3), H1 = c_{a,1} = 1 and H2 = -a, so this
  is the same span as the plan's `(phi, -A phi)` (see minor m3). A third arm carries no feature.
- **Final stage.** `final_stage` is EPL Algorithm 3. On the difference scale it is weighted least
  squares of `mu*_t - mu*_r` on phi, and the curve is multiplied by `b - a`. On the CRR scale it is a
  weighted logistic fit of `mu*_t / (mu*_t + mu*_r)` with weight `w (mu*_t + mu*_r)`, whose logit is
  `log(mu*_t / mu*_r)`. The direction t over r is tested by mutation in both scales.
- **CV size selection.** `_cross_validate` is EPL Algorithm 4 with the paper's own remedy for
  leakage. The CV folds are the outer nuisance folds. On each training fold `T_j`, `data.subset`
  refits the nuisances with 5 inner folds, then debiases and fits every size. The risk at fold `j`
  uses the outer out-of-fold pseudo-outcomes (on the outcome scale, as the predictions are), which
  were trained on `T_j`. The final refit at the chosen size uses the outer nuisances. Clusters stay
  whole: the outer folds use `make_folds(cluster=...)`, and the inner folds use the cluster codes that
  `subset` re-derives. Tests and a row-split mutation cover both levels.
- **Order of refusals.** The availability check, `_estimate_effect_curve` (two bases, a final
  learner with `model=`, a final learner on the log ratio) and `EPEstimator.check` all run before any
  learner. `check` covers R3 and collinear members. `EPMethod.__post_init__` refuses R1 and the
  unread settings at construction. Each refusal has a `NeverFit` test.
- **Weights in the nuisance fits.** The outer and inner nuisance fits receive the row weights
  (`test_the_row_weights_reach_every_outer_and_inner_fit`, 2 + 2 x 5 fits).
- **Stability wording.** The `stability()` and `CurveStability` docstrings, the user guide and the
  technical reference all describe split sensitivity on the same data and say a low value does not
  mean the curve is well determined. They point to `heterogeneity_test` and the projection's
  intervals.
- **Rescue claim.** The technical reference ties the rescue to the noise level and gives the
  mechanism (the `Y - mu_n` residual) and the pilot readings, as amendment rev 2.4 requires.
- **No backward-compatibility code.** `EP_NOT_YET_REFUSAL` is removed, not aliased. `fitted_method`
  moved from a ClassVar to a field without a shim. There is no `__setstate__` and no migration.

## Majors

**M1. The EP-specific uses of the row weights have no witness.** Three mutations survive:
- the row weight in the debiasing weight (`ep.py:595`, `weight=rows * weight`);
- the weights of the final stage (`ep.py:880`, `pieces.rows`);
- the weights of the CV risk (`ep.py:938-940`).

The only weight test (`tests/unit/test_ep_contract.py:484`) checks that the outcome learner
receives some non-constant weights. The exact tests call `final_stage` and `debias` directly with
the population mass, so the wiring in `_pieces` and `_curve_at` is never tested with weights.

Fix: add a weighted law with a witness that fails without the weights:
- a frequency-weighted oracle law, where integer weights equal row replication, so the EP fit on
  the weighted frame equals the fit on the replicated frame to 1e-10;
- or the discrete law with non-uniform weights and the population target computed from the
  weighted cell masses.

Each of the three mutations above must fail it. For the CV weights, compare
`record.cv_risks` with a hand-computed weighted risk (see M2).

**M2. The CV risk table is not pinned.** Two mutations survive: evaluating each fold's curves on
its training rows (in-sample, the leakage Algorithm 4 warns about), and swapping `D_t` and `D_r` in
the CV risk (`ep.py:913`). `test_the_sieve_record` checks only that `chosen == argmin(cv_risks)`.

Fix: with `CurveSpy`, recompute each size's risk from the per-fold curves, the outer pseudo-outcomes
(`effect_curves._pseudo_outcomes` on `fit.fit.nuisance`) at the held rows, and the row weights.
Assert equality with `record.cv_risks` at 1e-12, on a weighted frame. This one test kills all three
CV mutations (rows, direction, weights).

**M3. A declared size above the family's maximum is clamped without a word.** `member()`
(`ep.py:784`) returns the full family when `size >= max_size`, and neither `sizes()` nor `check()`
refuses. `EPMethod(sieve=Sieve(Cosine(["W"], 4), size=9))`, or a schedule returning 9, fits the
5-term member. The `SieveRecord` and the summary still say "size 9" (reproduced:
`sizes=(9,), chosen=9` with 5 terms). For a schedule `k(n)` this silently replaces the declared
`k(n)` that the Theorem 4 and 5 claim names, and the record misstates the fit. CLAUDE.md asks that
such a case be refused, not approximated. Fix: in `check` (before any learner), refuse a fixed or
scheduled size above `basis.max_size` (or below 1). Give the message and an alternative, add a
`NeverFit` test, and keep the record equal to the member actually fitted.

**M4. The user guide misstates why the default fit is experimental, and what its theory covers.**
- `docs/user-guide/conditional-effects.md:152-153` says "Every EP fit is labelled experimental: its
  study is declared and has not run." For the default (`size="cv"`), and for a declared
  `final_learner`, the label's reason is that no theorem covers the configuration (plan 2.6, and
  `ep_status`). Those configurations stay experimental after `ep-cate` runs. The sentence implies
  the opposite.
- `:149`, "Its theory says how fast the curve approaches the true effect", is also false for the
  default fit: EPL gives no rate for a CV-chosen size or a greedy final learner.

Fix, in plain words: a fixed size or a declared schedule waits on the study. A size chosen by
cross-validation (the default) or your own final learner is outside the source's theorems, so
those fits stay experimental. The rates hold only for a size schedule declared before the fit,
under the paper's conditions. The technical reference at `:187` should also name the theory
reason beside the unrun studies.

**M5. Plan deliverables for part (b) are missing and not recorded as deferred.** Plan section 6,
part (b), lists a new example notebook, `docs/examples/conditional-effects.ipynb`, executed and with
a slow-tier refit cell and an `index.md` entry. It also lists a README capability line
(`README.md:43`, which still describes only the declared curve). Neither is in the diff, and
`P1-progress-b.md` does not mention them. The evidence pages, grid rows and support rows wait for
the runs, which follows PR-a's precedent and is fine. Fix: add the README clause (the EP curve
without intervals, experimental), and either add the notebook or have the coordinator record its
deferral.

## Minors

- **m1. Summary.** `_summary/_effect_curve.py` passes the EP reason through `reason_kind`, so the
  default CV fit prints "This fit has a feature the validation study of its kind does not cover".
  There is no such study, and the actual gap is theory. Add an EP-specific reason kind, or print
  `status_reason` directly. Also, "(1 terms per component)" in the target sentence
  (`ep.py`, `_result`) should agree in number.
- **m2. Technical reference, schedule row (`docs/technical-reference/conditional-effects.md:179`).**
  Theorems 4 and 5 are for ERM over a fixed, uniformly bounded convex class `F` that meets C4. The
  default final stage is least squares over the growing, unbounded span of `phi_k(n)`, which is not
  literally that class. The claim was decided in the plan; the row should say the user must also
  judge that the final stage is ERM over such an `F` (or state a bounded class), not only C1 to C6.
- **m3.** `ep.py:23` and the technical reference `:155` write "H_2 = a". For eq (3) the paper's
  term is `H_2 = -a` (`c_{1,2} = -1`). The span is the same, so the arithmetic is right. Write
  "the span of H_1 = 1 and H_2 = -a".
- **m4. User guide.**
  - `:144`: "cosines of each modifier" leaves out the indicators the default uses for categorical
    modifiers.
  - `:155`: "the same best line" is wrong for a non-linear `model=`. Use "the same projection".
  - `:142-144`: "several times" rests on an unrun pilot. Add "in a simulation" or link to the
    technical reference's paragraph.
- **m5. Weights test.** `test_ep_contract.py:484` uses one spied regressor, not the plan's 4.2
  ensemble with spied candidates. The treatment learner is not spied, and there is no
  strip-`sample_weight` mutation. PR-a's ensemble spy covers the shared path for the projection;
  pointing this test's treatment learner at a spy too would close the gap.
- **m6.** The plan (3.4) lists `fit_warnings` on the curve result, but `EPEstimator._result` never
  sets them. Only the inner-refit warnings reach `SieveRecord.inner_warnings`. Record the outer
  nuisance fit's warnings, or drop the field's EP claim.
- **m7. `EPMethod` docstring.** It names `fold_evaluation=True`, but the user's knob is
  `cv_evaluation=True`. The example imports `Modifiers` without using it, and shows only
  construction, not the smallest fit.
- **m8.** `test_a_final_learner_on_the_log_ratio` calls `refuses(effect, "", ...)`. The empty
  match always passes (pytest warns), so the R-text of `EP_FINAL_LEARNER_RATIO_REFUSAL` is not
  pinned. Match on "no seam passes that loss".

## Decisions in the progress log

Decisions 1 to 8 were accepted by the coordinator, and I found nothing against them. On decision 4,
the replacement for the 4.3 equality is sound: the estimating-equation test checks both parts to
1e-10, and the oracle equality holds to 1e-10. The `1/g` mutation breaks both, as my mutation run
confirms.
