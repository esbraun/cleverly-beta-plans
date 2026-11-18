# X106 part K2c comparison plan: the penalized L1 path

Rev 1, 2026-11-18. Owner (implementation): cloud thread "Speed up C-TMLE candidate search".
Design review: an Opus medium subagent, independent of the implementer's context. Parent plan:
[comparison-plan.md](comparison-plan.md) (K2, rev 2.2; sections "Penalized path", "K2c" and
"Rev 2.1"). X106 plan rev 3, sections 2.1 (modes, M1), 2.2 (pairs), 2.4 (replay) and 3.11 K2.
Procedure: `external-review/scaling-assessment-2026-11-14/review-procedure.md`. Baseline:
cleverly-tmle main `1231ef9` (after K2a #718 and K2b #719). Evidence:
`rows/X106/K2/evidence/k2c-stage0/` (stage 0), then `evidence/<date>/` for acceptance.

## Owner decisions this plan follows

- Eric, 2026-11-18, thread: the penalized path is C-TMLE's own candidate generator, not a nuisance
  the user supplies, so its scaling is the library's job. "We do want the speedup."
- Eric chose "Optional glmnet accelerator" on the decision card, and wrote "allow glmnet
  accelerator extra and speed up our own solver".
- Eric chose glmstar (GPL-2.0-only) over python-glmnet as the accelerator's binding, with the
  license stated on the card.

## Readers of the path

`learners/_l1_logistic.py` serves three readers. The accelerator touches only the first two.

| reader | what it calls | penalties |
| --- | --- | --- |
| `strategy="lasso"` (`ctmle.py:4744`), every branch: the indexed path and the final step | `penalty_path` on the declared or default grid | positive, then 0 when the grid ends at 0 |
| `strategy="derivative"` (`ctmle.py:3530`), the penalty pair through `cv_penalty` | `penalty_path` on two penalties per fold | positive |
| the omitted-variable sensitivity refit for lasso fits (`sensitivity/omitted_variable.py:1152`) | `L1Logistic(0.0).fit`, so `_mle` only | 0 |

The default greedy strategy never calls the path.

## Stage 0 (done, main `1231ef9`)

Files: `k2c-stage0/l1_profile.py`, `profile_p4.txt`, `profile_p20.txt`, `proto.py`, `proto.log`,
`determinism.py`. One default-grid path, n = 66,667 (a selection-fold training size at 100k),
binary, threads 1.

- Unprofiled path: 3.4 s at p = 4, 6.7 to 7.5 s at p = 20. The time is NumPy-bound, so the profile
  is honest here (unlike K2a's per-row loop). At p = 4: `objective` 0.90 s over 385 calls (the line
  search and convergence tests of `_descend`), `_cd_class` 0.84 s, `_hessian_parts` 0.90 s (0.24
  s of it in `np.column_stack`), the KKT gradient 0.44 s. At p = 20, `_cd_class` 2.4 s,
  `_hessian_parts` 2.4 s (1.1 s in `column_stack`), `objective` 1.0 s.
- The path is bitwise reproducible run to run in one process (`determinism.py`).
- **Exact changes are worth little.** Three bitwise candidates were prototyped by patching in
  process: a cached `[1, z]` matrix read with `take(axis=1)` in `_hessian_parts`, a cached `z**2`
  for the coordinate scales, and a contiguous `z.T` for the coordinate columns. All three keep every
  intercept and coefficient bitwise on binary p = 4 and p = 20 and on three-class p = 6. Together
  they give 1.0x at p = 4 and 1.08 to 1.11x at p = 20, below plan 2.2's practical scale.
- **Layout moves bits.** Plain fancy indexing (`z1[:, cols]`) returns an F-ordered design, which is
  faster (1.19 to 1.42x at p = 20) because BLAS takes another kernel, and changes the last bits of
  the gradient. So a real in-house gain needs a non-bitwise change, and every layout change must
  be checked for bits, not assumed.

## K2c-1: speed up the built-in solver

Stage 0 shows the bitwise route stays near 1.1x. The remaining in-house gain is algorithmic, and
it moves bits, so K2c-1 is an E component that is not bitwise (plan 2.4, second bullet) under the
M1 (b) contract.

- **Candidate changes, in prototype order.**
  1. Active-set cycling (glmnet's scheme): after one full coordinate sweep, cycle only the nonzero
     coordinates until they settle, then one full sweep to confirm. A coordinate that enters
     reopens the full sweep.
  2. Sequential strong rules on the warm-started path: skip coordinate j at penalty λ_k when
     |gradient_j(λ_{k-1})| < 2λ_k − λ_{k-1}, then check every skipped coordinate's KKT
     condition after convergence and re-solve with violators added. The final KKT test over all
     coordinates is unchanged, so no screening error survives.
  3. F-ordered designs in `_hessian_parts` and `_cd_class` (the layout stage 0 found faster).
  4. Fewer full objective evaluations in `_descend`'s line search: accept the unit step on the
     quadratic model's predicted decrease, and evaluate the objective only on a backtrack.
- **Gate.** A stage-1 prototype must reach at least 1.25x on the p = 20 path and at least 1.10x at
  p = 4, with KKT at most 1e-10 at every penalty, before implementation starts. If it does not,
  K2c-1 keeps only the bitwise changes that pay for themselves, or is withdrawn, and the packet
  says which.
- **Numerical contract.** Every penalty still meets `KKT_TOLERANCE = 1e-10` under the unchanged
  `_kkt`. The separation refusal (`L1ConvergenceError`), the null-gradient shortcut and `_mle` at
  penalty 0 are unchanged. `_mle` is not touched, so the sensitivity refit stays bitwise.
- **M1 (b) floats that feed comparisons.** These are the lasso strategy's candidate risks
  (selection `risk == risk.min()`, the indexed path's stop), the derivative strategy's
  cross-validated penalty choice, and the KKT acceptance itself. The witness counts, on its
  fixtures, the decisions within δ = 1e-9 relative of a tie. The replay below supplies the study
  evidence.
- **Replay (plan 2.4).** The validation-grid rows whose studies call the path are listed before
  the run: the lasso cells of `canonical_ctmle_sequences.py` and `ctmle_sequence_properties.py`,
  `_option_patience_laws.py` (lasso under patience), and the derivative studies
  (`canonical_ctmle_derivative.py`, `ctmle_derivative_laws.py`, `ctmle_derivative_properties.py`,
  `ctmle_derivative_dr_pilot.py`). The implementer confirms the list against
  `tests/canonical/` manifests and the grid. Per study, a fixed key set is declared, including
  every replicate whose lasso selection or derivative penalty choice sits within δ of a tie.
  Baseline and candidate refit those keys under the isolation rule. Exact keys, counts,
  selections and statuses are required, with estimates and SEs inside testing-strategy.md's
  float tolerance. A near-tie flip regenerates that study under the normal rule; it is not a
  defect. A replay over 90 minutes goes to a runner thread.
- **Acceptance cells** (2.2 pairs from a 5-pair pilot, thresholds fixed now):
  - P1: the default-grid lasso fit at 100k (`lasso_default`), the lower bound of baseline over
    K2c-1 at least 1.10.
  - P2: the path alone at n = 66,667, p = 20, lower bound at least 1.25.
  - N1: the 10k lasso fit, the upper bound of K2c-1 over baseline at most 1.10; incremental stage
    RSS at most 1.05 (20 MiB floor).
  - Descriptive: the derivative fit at 100k, three-arm lasso at 100k, and p = 50.
- **Witnesses.** KKT at most 1e-10 on every penalty of binary, weighted and three-class fixtures.
  Coefficients within 1e-8 of the baseline path (the KKT tolerance bounds the optimizer's
  distance only up to curvature, so this is a measured tolerance, declared before the run). A
  strong-rule mutation control: with the post-convergence KKT check removed, a fixture built to
  violate the rule returns a wrong active set, and the test sees it. An active-set mutation
  control: without the confirming full sweep, a fixture whose new coordinate enters late fails
  the KKT test.

## K2c-2: optional glmstar accelerator

- **Activation.** Explicit only: a new `l1_solver=` keyword on `CTMLE`, `"builtin"` (default) or
  `"glmnet"`, read by the lasso and derivative strategies. Installing the extra does not change
  results by itself. Results then never depend on what happens to be installed, and every
  existing study row is unchanged. The other strategies refuse `l1_solver="glmnet"` as a
  selector-only setting, as they refuse other selector settings.
- **Extra.** `cleverly[glmnet]` = `glmstar>=0.7.1` (a floor only, per the dependency policy). Not
  part of `all`, because it is GPL-2.0-only and adds about 390 MB. The dependency docs
  (`docs/development/contributing.md#add-an-optional-dependency`) are followed.
- **Import and identity.** Imported lazily, only when `l1_solver="glmnet"` is fitted. The import
  takes about 1.3 s because glmstar imports pandas, statsmodels and matplotlib. glmstar installs
  the top-level module `glmnet`, which python-glmnet also uses, so the adapter checks
  `importlib.metadata.version("glmstar")` and that the imported module belongs to that
  distribution. Otherwise it refuses with an error that names the conflict and the install
  command.
- **Adapter contract.** It solves the same objective: mean weighted negative log-likelihood plus
  λ‖b‖₁, with an unpenalized intercept.
  - **Inputs:** the standardized columns `_Problem.z`, `standardize=False`, weights normalized to
    mean 1, the positive penalties below the null gradient in one warm-started call, and
    `thresh=1e-14`.
  - **Multinomial:** uses glmstar's ungrouped multinomial, mapped to cleverly's symmetric
    parametrization and checked by KKT.
  - **Penalties left with the built-in solver:** penalties at or above the null gradient keep the
    built-in null fit, and penalty 0 keeps `_mle`.
  - **Polish:** every returned penalty is checked with the built-in `_kkt`. Where the residual is
    above 1e-10, the built-in `_solve` polishes from glmstar's solution; the survey saw this on
    11 to 12 of 99 penalties.
  - **Refusals:** `L1ConvergenceError` and its text are unchanged. A glmstar failure (an
    exception, non-finite output, or a path shorter than the grid) falls back to the built-in
    solver for that path, and the record says so.
- **Record.** The C-TMLE selection record gains `l1_solver` (the solver used) and, per branch, the
  number of penalties the polish re-solved. A fallback is recorded, never silent.
- **Mode.** An opt-in option that solves the same objective to the same KKT tolerance, so not
  mode A. Its numbers differ from the built-in solver's below that tolerance, so the M1 (b)
  contract and the replay above apply with `l1_solver="glmnet"` as the candidate arm. The option
  gets a row in the option table (M11). A near-tie flip under the option does not regenerate the
  default rows. It goes in the option's evidence, and the option's documentation says results
  agree with the built-in solver to the KKT tolerance, not bitwise.
- **Acceptance cells:**
  - G1: `lasso_default` at 100k, built-in against glmstar, lower bound at least 1.50.
  - G2: the path alone at p = 20, lower bound at least 2.0.
  - N1: the 10k lasso fit, upper bound at most 1.10 (the import cost is paid once per process and
    is measured inside the stage, so it counts).
  - Descriptive: derivative at 100k, three-arm lasso, weighted lasso, and p = 50.
- **Witnesses.** These run only where glmstar is installed: a test module skipped without it, plus
  one CI job that installs the extra.
  - KKT at most 1e-10 on every penalty: binary, weighted, three-class, and a grid ending at 0.
  - The identity check refuses a stand-in `glmnet` module.
  - Fallback on an injected glmstar exception, recorded.
  - A mapping mutation control: with the weights left unnormalized, KKT fails before the polish.
  - Selections equal to the built-in solver's on the fixtures, with ties within δ counted.
- **Platforms.** Wheels exist for Windows amd64, Linux x86-64 and macOS arm64 on cp311 to cp314.
  Only Linux was run. The CI job runs on Linux. The docs say other platforms build from the sdist
  (a C++17 compiler is needed) and that Windows and macOS were not run by this part.

## Order, PRs and study impact

- **Order and PRs:** K2c-1 first, then K2c-2 on top of it, so the polish and fallback use the
  faster built-in solver. One PR each, each merged on green with a post-merge check.
- **K2c-1 study impact:** none if the replay holds; otherwise the studies whose decisions moved
  are regenerated under the normal rule.
- **K2c-2 study impact:** none on the default rows; the option's own evidence is the replay.
- **Rollback:** either PR reverts alone. K2c-2's keyword and extra leave with it.

## Questions for the design review

1. Is explicit activation right, or should an installed extra be used automatically for the lasso
   strategy (faster for users, but results would depend on the environment)?
2. Is the 1e-8 coefficient tolerance for K2c-1 the right declared measure next to KKT 1e-10, or
   should the witness bound the objective gap instead?
3. Does the replay list cover every grid row that reads the path?
4. Should K2c-1 proceed at all if its prototype clears the gate only at p = 20, given that the
   accelerator gives 3.7x across p?
