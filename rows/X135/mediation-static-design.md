# X135 (4): the `medoutcon` comparator of `mediation-static` (design, 2026-12-03)

Code: cleverly-tmle branch `claude/project-thread-nybilo` @ 3f71c38e:
`tests/studies/mediation_static_reference.py` (inputs, mutations, matched features, NumPy mirror
of `medoutcon`), `tests/canonical/medoutcon/medoutcon_learners.R` (new; matched `sl3` learners),
`medoutcon_runner.R` and `Dockerfile` (placeholders replaced), the record hooks in
`tests/studies/mediation_static.py` (docstring paragraph, pending reason, `COMPARATOR_DECLARATION`,
`REFERENCE_ENVIRONMENT`, `REFERENCE_METADATA`, `reference_sample`), `regenerate.py`
(`--reference-only` routing, `tests/canonical` mounted with the learners and the harness), the
manifest's pending `comparator` block, `provenance-revisions.md`, `tests/tiers.py`,
`tests/unit/test_mediation_static_reference.py`. Sources: `medoutcon` @ 307b5767 (`R/medoutcon.R`,
`R/estimators.R`, `R/fit_mechanisms.R`, `R/utils.R`, read first-hand in the cloud), plan X5 5.5,
`sl3` 1.4.5 = commit 4bb008e6 (tlverse r-universe build of 2026-11-08; not on CRAN).

## What the record already declares

X5 registered `mediation-static` (`MediationTMLE`, laws S with Z and S0 without, 1,200 primary
replicates at n = 2000, truth-cell learners all correctly specified) on Python evidence with
`medoutcon` pending, comparison "matching implementation" and the default `Margins()`. Plan 5.5:
compare point estimates and SEs; `medoutcon`'s u is Lemma 1's and its cross-fitting is per contrast;
those are documented differences, not disagreements. Runner and image were refusing placeholders.

## Design

- **Reference-only** on the committed subject rows (X59 machinery). `reference_sample` re-draws the
  replicate as drawn (no subject fit, so no refit drift): `W1..W3, A, [Z], M1, M2, Y`,
  `design__mutation`.
- **R side.** One `medoutcon(estimator = "tmle", contrast = c(a', a*))` call per contrast
  (theta11, theta10, theta00), `cv_folds = 10`, `max_iter = 10`, `tiltmod_tol = 2`, `g_bounds` at
  the subject's `5 / (sqrt(n) log n)`; effects as differences of two contrasts' estimates and EIFs
  (exactly what `medoutcon`'s `effect = "direct"/"indirect"` does internally). SE =
  `sqrt(var(eif) / n)`, `medoutcon`'s own (initial EIF). Folds come from the harness's per-replicate
  seed.
- **Matched learners** (`Lrnr_x135_matched`, one R6 `sl3` learner with a role):
  `g`, `q` logistic GLM on every covariate `medoutcon` passes (`q` reads `A, W1, W2, W3`: the
  subject's GLM is the same superset); `b` logistic GLM plus `A x M2`; `h`, `r` logistic regression
  on the law's true logit (the subject's `TrueLogit`); `u` least squares per (A, Z) cell on 1 and
  `E[b(a', z, M, W) c | A = a', Z = z, W]` with `medoutcon`'s `c` and bounds (`u_feature`; equal to
  the supplement's Lemma-1 regression where no bound binds, tested); `v` least squares per arm on 1
  and `E[sum_z q(z | a') b(a', z, M, W) | A, W]` (`v_feature`, the subject's `true_pseudo_features`
  v column). Constant columns (`Z := 1` on S0) are dropped. `medoutcon` replaces `q`, `r` by
  intercept GLMs on S0 itself. Every class is correctly specified.
- **Comparison.** Not exact: folds, submodel and variance differ by design. Every replicate of every
  estimand is paired (`reference_replicates` 1,200 each) and read under `Margins()` in
  `equivalence.csv` (paired mean difference within 0.15 pooled SD, RMSE non-inferiority,
  calibration, and `medoutcon`'s own truth rows).
- **NumPy mirror** (`mirror`): `cv_eif` and `est_tml` restated with the same learners (normalized
  weights, bound_precision 1e-5, glm2 tilts with the `tiltmod_tol` guard, the `se / log n` stop,
  the v intercept tilt), on its own folds. Over all 1,200 replicates of each law, mirror against the
  committed subject:

  | | paired mean diff (SD) | 99% upper (SD) | corr | bias (SD) | coverage | SE ratio |
  | --- | --- | --- | --- | --- | --- | --- |
  | S theta11 | -0.032 | 0.037 | 0.998 | -0.060 | 0.948 | 0.982 |
  | S theta10 | -0.009 | 0.024 | 0.981 | -0.023 | 0.930 | 0.955 |
  | S theta00 | -0.030 | 0.034 | 0.998 | -0.020 | 0.944 | 0.978 |
  | S ide | 0.010 | 0.022 | 0.986 | -0.007 | 0.943 | 0.955 |
  | S iie | -0.014 | 0.034 | 0.964 | -0.020 | **0.921** | 0.943 |
  | S ite | 0.001 | 0.006 | 0.998 | -0.024 | 0.947 | 0.982 |
  | S0 (six rows) | at most 0.004 | at most 0.012 | >= 0.995 | at most 0.015 | 0.942 to 0.963 | 0.984 to 1.026 |

  Similarity and non-inferiority pass with a wide margin (largest 99% upper 0.037 of 0.15). One
  risk: `medoutcon`'s S iie coverage 0.921 (1,105 of 1,200) has a Clopper-Pearson 99% lower bound
  0.8986, just under the 0.90 floor, so its own truth row is predicted narrowly red. The subject's S
  iie (0.937) is the documented limitation of law S (record docstring, `DIAGNOSED`); `medoutcon`'s
  initial-EIF SE (ratio 0.943 there) lowers it further.
- **Mutations** (`CLEVERLY_X5_MUTATION`, input side; smoke only): `flipped_treatment` (A handed as
  1 - A; mirror on 10 replicates: every effect row's paired mean difference 70 to 150 margins) and
  `permuted_mediators` (rows of (M1, M2) permuted by a declared stream `x135-mutation`; iie 38 and
  nie 56 margins). Readings: every effect row's `margin_utilization` >= 1, and the iie / nie rows'
  `margin_utilization` >= 1.

## Cost

Mirror: 1.7 s (S) and 0.4 s (S0) per replicate. R: three `medoutcon` calls x ten folds with `sl3`
overhead and the R feature loops (40 quadrature nodes per row): guess 10 to 40 s per replicate,
2,400 replicates: 7 to 27 local CPU-h; the smoke measures it. Stop rule 50 local CPU-h. The image
installs `caret` and other `sl3` imports from CRAN (build about 20 to 40 min, once).

## Open for the design review

1. The predicted red `medoutcon` S iie truth row. Options: (a) declare `accepted_reference_failure`
   now (the driver then raises if every reference row is valid: a coin flip either way); (b) run as
   declared, and if the run refuses only on `reference validity` for `medoutcon` S iie (or theta10),
   the registration declares the exception with the reason written here and re-finalizes (a rerun:
   the key changes; deterministic seeds give the same R rows); (c) something else. Which is right?
2. Are the matched learners correctly specified for `medoutcon`'s targets (u per (A, Z) cell; v per
   arm; b and q GLM supersets), and is matching the truth cell the right comparison for "matching
   implementation"?
3. Mirror fidelity: anything in `cv_eif` / `est_tml` it does not reproduce (normalized weights,
   `round(u_int, 10)`, the q tilt on natural effects, bounds on h, the v tilt weights)?
4. Pins: GitHub archives cannot be downloaded in the cloud, so the Dockerfile prints their sha256
   rather than checking one. Acceptable, or must the smoke's printed digests be written into the
   Dockerfile before stage 2?
5. Mutation strength and the smoke prefix (10 replicates per law).
