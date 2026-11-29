Fit a cross-fitted AdaptiveIPTW regime with missing data, point estimates only (X81 (b))

**Claim.** A cross-fitted `AdaptiveIPTW` fit with `interventions=` and `delta=` or
`treatment_delta=` now fits, where refusal R17 stopped it. Each regime key reads the composite
indicator $\Delta_A \Delta 1\{A = d(W)\}$ with the composite mechanism at $d(W)$. Fold $k$'s
reduced regression trains on leave-two-folds-out designs, and one pooled $\epsilon$ tilts every
fold, as for the arm keys. The mechanism is estimated, so the status is
`estimated_mechanism_plugin`: no interval, and `plugin_std_error` is a diagnostic only. No
support row covers the fit yet, so it carries the `experimental` label until its declared study
`adaptive-iptw-regime-missing-crossfit` runs and registers. No result that ran before moves, so
no study regenerates.

**Read first:** `tests/unit/test_adaptive_iptw_regimes.py`, `TestW20CrossFittedRegimeWithMissingData`.

**What changed.**

- `src/cleverly/estimators/iptw.py`: R17 and its branch in `_check_iptw` are deleted. The
  regime path already built fold-wise slabs from `NuisanceEstimates.at_fold`. R21 (a
  cross-fitted regime at `n_folds=2`) still refuses before any learner.
- Support row `AI.points_regime_missing` is renamed `AI.points_regime_missing.in_sample`, which
  is what it always covered. The cross-fitted rows come with the study's registration.
- New study module `tests/studies/adaptive_iptw_regime_missing_crossfit.py`, with its properties
  module, the declared-run driver `tests/canonical/adaptive_iptw_regime_missing_crossfit/regenerate.py`,
  and a design test. The study is declared and not yet run, so it is not in the registry. It has:
  - a primary of 1,000 replications on law C at `n = 3,000`;
  - bias cells for `ey_regime[d]`, `ey_regime[s]` and `ate_regime[s vs d]` with a missing
    outcome, and for `ey_regime[d]` with a missing treatment on law MA at `n = 7,000`;
  - a targeting-necessity pair on the rule-aligned perturbed fit. The population model gives a
    first-order untargeted displacement of 1.110 targeted SDs; the measured cross-fitted one is
    1.073 ± 0.027. The sizing rule reads it beside the model's paired variance, an upper bound of
    the measured one, and the floor of 1.0 holds with probability 0.978 at 800 (0.923 at 400).
    With no defect a red displacement has predictive probability about 0.03, and it stays a
    defect suspect: a diagnose-first clause would excuse a defect that removes a tenth of the
    displacement with probability about 0.41.
  - 800 replications per scene, which is the smallest multiple of 400 that the gate's sizing rule
    passes. The design test recomputes every declared number.
- Docs: the S3 and S9 rows of `adaptive-iptw.md`, its instrument table and Validation section;
  `evidence.md`; `scope-and-refusals.md` (R17 removed); `natural-extension-verdicts.md` (am) and
  (ao); `method-evidence/adaptive-iptw.md`; and roadmap line X81 (b), which is deleted.

**Evidence.**

- W20 (`test_adaptive_iptw_regimes.py`, 11 tests): on a three-arm composite law with a missing
  outcome and a missing treatment, at three folds, the test builds the slabs, the mechanism, the
  round-0 and final reduced regressions, $\epsilon$, and the psi and influence curves of
  `ey_regime[d]`, `ey_regime[s]` and `ate_regime[s vs d]`. Each equals a test-side fold-wise
  loop to `1e-10`. The test also checks that $|\epsilon_0| > 10^{-4}$.
- Five mutations of the test-side loop each move psi by more than `1e-6`:
  - M1, dropping a factor;
  - M2, the response mask;
  - M3, the density weight;
  - M4, regressing $Y$ for $g^*(a \mid W) Y$;
  - M5, a pooled design.
- `test_adaptive_iptw_foldwise.py`: fold 0's grid function is unchanged when fold 0's $A$, $Y$
  and missingness flag are flipped, for $\Delta$ and for $\Delta_A$. Folds 1 and 2 move. A pooled
  design leaks.
- Source mutations on a hashed copy of `iptw.py`, restored and verified:
  - the production mechanism in place of the fold slab fails 10 tests;
  - the wrong mechanism column fails 6 tests.
- The property module has no committed rows, so it joins `UNCOMMITTED_MODULES` and the
  differential's `SYNTHETIC_MODULES`. Its four clauses each have a binding witness in
  `tests/canonical/clause-bindings.csv`.
- Refusal, untrainable-factor, surface, support-label and refute tests cover the new
  composition. The capability sweep gains two kinds.

**Study.** Run with `python tests/canonical/adaptive_iptw_regime_missing_crossfit/regenerate.py
--output <empty dir> --jobs $(nproc --all)`, with the BLAS threads at 1. One property draw takes
1.84 s and one primary replicate 0.44 s. The budget is 0.8 CPU-h. A 4-replicate smoke of the
driver exits 0.

**Docs impact waivers.**

Docs-waiver: docs/technical-reference/cv-tmle.md: routed by PR 1's `_nuisance.py` change on this branch; the page describes one nuisance fit per outer fold and never the AdaptiveIPTW slabs or regimes, which the AdaptiveIPTW page owns
Docs-waiver: docs/technical-reference/index.md: the support-row edit only renames the in-sample row; the page's AdaptiveIPTW row names no regime or missing-data scope, and the cross-fitted rows, the grid row and the method-evidence page come with the study's registration

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XdcYjeihFxvawytEx
