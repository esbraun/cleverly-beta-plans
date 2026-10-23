# X82 part G2d plan: a declared mechanism learner for the consistent-mechanism bound (rev 1)

- Row: X82 part G (TRACKER row 31), follow-up G2d. Thread "E-value and sensitivity bounds (X82
  part G)" (cmsg_01SGEzGjUnRawkmyRzYxJfL9SNbmS1VGqTQkywVxNhruX6).
- Source: the review of the collaborative-tmle notebook (cleverly-tmle #437, #440). That review
  named a declared `mechanism_learner=` on the bound as the way to support the per-arm OAT fit.
- Parent: `X82-G-plan.md` rev 2, G2b-2 (`assume_consistent_mechanism=True`, cleverly-tmle #408).
- Branch: `claude/project-thread-2bgycm` in both repos.

## 1. The gap

`assume_consistent_mechanism=True` computes the point bound of a selecting `CTMLE` fit. It
refits the fit's `treatment_learner` on every mechanism covariate, once per draw, on the draw's
folds (`_full_mechanism`). A lasso fit refits `L1Logistic(0.0)` instead.

A per-arm outcome-adaptive fit (`is_per_arm_oat`) declares a treatment learner that reads one
column, the outcome prediction at one arm. That learner cannot fit the full adjustment set. The
bound therefore raises `CapabilityError` (`IMPLEMENTATION_GAP`, roadmap X82)
at `src/cleverly/sensitivity/omitted_variable.py` `_consistent_draws`. The notebook cannot show
the bound on its main fit.

## 2. The change

| item | decision |
| --- | --- |
| keyword | `mechanism_learner=None` on `omitted_variable_bounds`, `robustness_value` and `contour_data`, beside `assume_consistent_mechanism` |
| meaning | the learner that fits the treatment mechanism on every mechanism covariate for the representer of the point bound. It replaces the fit's `treatment_learner` (or `L1Logistic(0.0)` on a lasso fit) in `_full_mechanism`. It is resolved with `resolve_learner` and cross-fitted on each draw's folds, as today |
| per-arm OAT | the refusal stays when `mechanism_learner` is `None`, and its `alternative` names the keyword. With a learner, the bound runs |
| other selecting `CTMLE` fits | the keyword overrides the default refit. Omitted, the output is unchanged bit for bit |
| `DRTMLE` | `ValueError`: that bound reads the fit's own primary mechanism and refits nothing, so a learner has no use |
| without `assume_consistent_mechanism=True`, or on a fit that the keyword does not lift | `ValueError` naming the keyword it needs |
| missing treatment | still refused. No composite-mechanism refit exists (unchanged) |
| limits | none. The bound stays a point bound with the `consistent_mechanism` limit refusal of #408 |
| printed assumption | `_consistent_mechanism_assumption` names the declared learner: "one refit of the declared mechanism learner `<repr>` on every mechanism covariate" |

Theory. The bound of Chernozhukov et al. (2022), Theorem 2, uses the Riesz representer of the
full-covariate mechanism. Under the stated assumption, any consistent estimate of that mechanism
gives the representer. The declared learner is the user's statement of that consistent estimate.
It adds no new estimand and no new limit. No study is needed, because the reading is a point
bound (L1 by theorem, as in G2b-2).

## 3. Witnesses and controls

| check | kind |
| --- | --- |
| a non-OAT selecting `CTMLE` fit: `mechanism_learner=<the fit's own treatment_learner>` reproduces the default bound bit for bit | equality witness that the keyword reaches `_full_mechanism` and nothing else |
| a per-arm OAT fit with `mechanism_learner=GLM()`: `nu2` equals the plug-in `E[alpha^2]` computed by hand from a `GLM()` propensity cross-fitted on the draw's folds | nonzero witness |
| mutation control: an intercept-only mechanism learner moves `nu2` by more than 10% on the same fit | fails if the keyword is ignored |
| a per-arm OAT fit without the keyword still refuses, and the message names `mechanism_learner=` | refusal witness |
| `ValueError` without `assume_consistent_mechanism=True`, on `TMLE`, and on `DRTMLE` | refusal witnesses |
| `repeats` above 1: each draw refits the declared learner on its own folds | per-draw witness, as in `test_omitted_variable_repeats.py` |

## 4. Documentation

- `docs/technical-reference/validation-methods.md`: the consistent-mechanism paragraph and its
  refusal table row for the per-arm OAT fit.
- `docs/roadmap.md` X82: the per-arm OAT entry moves to done.
- The collaborative-tmle notebook adopts the keyword in its own X86 (c) thread after this merges.
  This PR does not edit the notebook.

## 5. Out of scope

- Confidence limits for any consistent-mechanism bound: they keep the #408 refusal.
- A mechanism learner for `DRTMLE`, and the composite mechanism under missing treatment.

## 6. Review (plans #371) and how it is applied

| finding | applied |
| --- | --- |
| P1: name the covariate set | the refit reads `data.mechanism_covariates`, which equals the full adjustment set `data.covariates` on a per-arm fit. A recording learner checks the width it is fitted on |
| P2: which `nu^2` | the path uses the caller's `nu2_estimator` (default doubly robust). The witness compares both estimators against the ordinary TMLE with the declared learner as its mechanism |
| P3: g bounds and provenance | the representer reads the fit's `g_bounds`, as before. The ordinary-TMLE witness uses the same declared bounds. `SensitivityBounds.mechanism_learner` and `to_dict()` record the learner fingerprint |
| P4: the printed assumption | it says the bound holds only if the declared learner is consistent, and the package does not check it. The refusal's `alternative` names `mechanism_learner=` and the ordinary TMLE |
