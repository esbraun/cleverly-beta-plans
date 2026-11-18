# X106 part K2c comparison plan: the penalized L1 path

Rev 2, 2026-11-18. Rev 2 adopts every finding of [design review 1](K2c-design-review.md)
(14 major, 12 minor, 4 nit; K2c-1 and K2c-2 REVISE). The "Rev 2 changes" section at the end maps
each finding to its fix. Owner (implementation): cloud thread "Speed up C-TMLE candidate search".
Design reviews: Opus medium subagents, independent of the implementer's context.

Parent plan: [comparison-plan.md](comparison-plan.md) (K2, rev 2.2; sections "Penalized path",
"K2c" and "Rev 2.1"). X106 plan rev 3: sections 2.1 (modes, M1), 2.2 (pairs), 2.4 (replay), M11
and 3.11 K2. Procedure: `external-review/scaling-assessment-2026-11-14/review-procedure.md`.

Baseline: cleverly-tmle main `1231ef9` (after K2a #718 and K2b #719). If K2c-1 is withdrawn,
K2c-2 builds on main, and its built-in arm is main's solver.

Evidence: `evidence/k2c-stage0/` for stage 0, `evidence/k2c-stage1/` for the prototype gate,
then `evidence/<date>/` for acceptance.

## Owner decisions this plan follows

- **Who owns the path's scaling.** Eric, 2026-11-18: the penalized path is C-TMLE's own candidate
  generator, not a user-supplied nuisance, so scaling it is the library's job. "We do want the
  speedup."
- **Accelerator and built-in solver.** "Optional glmnet accelerator" on the decision card, and
  "allow glmnet accelerator extra and speed up our own solver".
- **Binding.** glmstar (GPL-2.0-only), chosen on a card that stated the license.

## Readers of the path

| reader | path calls | penalty 0 | K2c-1 | K2c-2 |
| --- | --- | --- | --- | --- |
| `strategy="lasso"`, every branch (indexed path and final step; `ctmle.py:4706-4760`) | `penalty_path` on the declared or default grid, per outer fold, or per nested inner fold plus the full-training fit | when the grid ends at 0 (the default does) | yes | yes, under `l1_solver="glmstar"` |
| `strategy="derivative"` with `lambdas=None` (`ctmle.py:3517-3530`) | `cv_penalty` fits the full 101-penalty default grid once per inner fold of every outer training set (`_l1_logistic.py:781-790`), then `penalty_path` on the chosen pair, which can be `(grid[-2], 0)` (`nearest_neighbour`, `:804`) | yes, in every inner fold, and possibly in the pair | yes | yes |
| `strategy="derivative"` with `treatment_candidates=` (`ctmle.py:3536-3567`) | none | none | no | refuses the option |
| `L1Logistic(penalty > 0)` as a learner (`_l1_logistic.py:861-863`), for example `binary_learners` in `canonical_ctmle_sequences.py:790, 794` | `penalty_path` on a one-value grid, so `_solve` | none | yes | no (the option does not reach `L1Logistic`) |
| `L1Logistic(0.0)`: the omitted-variable sensitivity refit for lasso fits (`sensitivity/omitted_variable.py:1152`) and any user learner at 0 | `_mle` only | yes | only through `_mle`'s helpers (below) | no |

The default greedy strategy never calls the path. The lasso probe (`lasso_default`) has four
covariates, so it is a p = 4 fit.

## Stage 0 (done, main `1231ef9`)

Files: `k2c-stage0/l1_profile.py`, `profile_p4.txt`, `profile_p20.txt`, `proto.py`, `proto.log`,
`proto-first-run.log`, `determinism.py`. One default-grid path, n = 66,667 (a selection-fold
training size at 100k), binary, threads 1.

**Time and where it goes.** The unprofiled path takes 3.4 s at p = 4 and 6.7 to 7.5 s at p = 20.
It is NumPy-bound, so this profile is honest (unlike K2a's per-row loop).

| function | p = 4 | p = 20 |
| --- | ---: | ---: |
| `objective` | 0.90 s (385 calls) | 1.0 s |
| `_cd_class` | 0.84 s | 2.4 s |
| `_hessian_parts` | 0.90 s (0.24 s of it in `np.column_stack`) | 2.4 s (1.1 s in `np.column_stack`) |
| KKT gradient | 0.44 s | |

**Determinism.** The path is bitwise reproducible from run to run in one process
(`determinism.py`).

**Exact changes are worth little.** Three bitwise candidates were prototyped:
- a cached `[1, z]` read with C-ordered `take(axis=1)` in `_hessian_parts`;
- a cached `z**2` for the coordinate scales;
- a contiguous `z.T` for the coordinate columns.

They keep every intercept and coefficient bitwise on binary p = 4 and p = 20 and on three-class
p = 6. They give 0.99x at p = 4 and 1.07 to 1.11x at p = 20 (`proto.log`).

**Layout moves bits.** Plain fancy indexing (`z1[:, cols]`) returns an F-ordered design. In the
first prototype run that design was 1.19x (`take`) and 1.42x (`take` with cached squares) faster at
p = 20, and not bitwise (`proto-first-run.log`, recorded from that run's output). A design-review
check also found that F-ordering `z` changes the null gradient's bits in 179 of 200 seeds.

## Invariants both subparts keep bitwise

- **What must not change.** `_Problem.z`, `_standardization`, `_null_gradient`,
  `default_penalty_grid` and `check_penalty_grid` stay bitwise. Layout changes are confined to
  local copies inside the solver helpers.
- **Why.** The null-gradient shortcut at `grid[0]` (`_l1_logistic.py:684`) fires only because
  `grid[0]` (`:317-322`) and `_Problem.null_gradient()` are the same arithmetic.
- **Witness.** `grid[0] == _Problem(...).null_gradient()` bitwise on binary, weighted and
  three-class in-sample fixtures.
- **Mutation control.** F-ordering `_Problem.z` must fail that witness on at least one of the
  fixtures (seeded so that it does).
- **`_mle` stays bitwise.** It keeps private copies of today's `_hessian_parts`, `objective` and
  `kkt` arithmetic (named `_mle_hessian_parts`, `_mle_objective`, and the unchanged `_kkt`). A
  witness hashes `_mle`'s output on binary, weighted and three-class fixtures against hashes
  recorded on the baseline.
- **What `_mle` staying bitwise covers.** The penalty-0 candidate of every lasso path, the
  sensitivity refit, and derivative pairs that end at 0 keep their bits.

## Decisions fed by the path (M1)

Each decision below is either bitwise or under the δ contract (M1 (b)). The replay requires every
discrete output in the third column to be exact.

| decision | code | replay requires |
| --- | --- | --- |
| null-gradient shortcut | `_l1_logistic.py:684` | bitwise by the invariant above |
| active-set membership `coef != 0.0`, unioned over folds into the record's `path` | `_l1_logistic.py:116-120`, `ctmle.py:4754`, `:4663` | exact `path` tuples, `selected_covariates`, `dropped` |
| the indexed path's argmin in every pass, and its stop | `ctmle.py:5309-5311` | exact `selected` and `stopped_at` |
| the final step's argmin | `ctmle.py:4830-4832` | exact `final` |
| the patience counter | `ctmle.py:5059-5135` | exact `stopped_at` |
| `cv_penalty`'s first minimum and the derivative pair | `_l1_logistic.py:796`, `:799-823` | exact chosen index and pair |
| the KKT acceptance and the refusal | `_l1_logistic.py:700-712` | exact refusal status and text |
| `_mle`'s internal KKT tests | `:591-593`, `:608` | bitwise by the invariant above |

**Active-set boundary.** A coordinate on the boundary `|gradient| = λ` can be exactly zero under
one solver and of order 1e-12 under the other, both within KKT 1e-10. The witness fixtures include
one constructed so that a coordinate sits within 1e-12 of the boundary. That fixture must show the
same active set, or the plan's claim of exact `path` tuples is withdrawn for K2c before
acceptance.

## Tolerances and δ (declared in stage 1, before any replay)

1. **Measure the perturbation.** Stage 1 measures, for each candidate change and the glmstar arm,
   the largest change on its fixtures in:
   - predicted probabilities (the primary measure, since every reader consumes propensities and
     the module already compares predictions under K > 2, `_l1_logistic.py:19-21`);
   - candidate risks;
   - `cv_penalty` risks;
   - final-step losses;
   - estimates and SEs.
2. **Set δ and the tolerances.** δ, and the probability, estimate and SE tolerances, are 10 times
   the largest measured change of each quantity. They are written into `k2c-stage1/tolerances.md`
   and committed before the replay starts. Plan 2.1's 1e-12 default does not apply, because the
   solver differs below 1e-10 in the gradient, and testing-strategy.md asks that a replay tolerance
   be declared before fitting (`:108`).
3. **Coefficient check (narrow).** A 1e-8 coefficient check applies to binary well-conditioned
   fixtures only, as a measured tolerance. The objective gap is reported in ulps, not tested.
4. **The δ witness asserts.** Every decision whose margin exceeds δ agrees exactly. A positive
   control, a fixture with a constructed near tie, proves the counter sees a tie.
5. **Finding near ties.** The committed artifacts store selections, not margins. So a baseline pass
   over every committed key of each replayed study records each decision's margin, and the keys
   within δ join the declared replay set. Stage 1 states the pass's cost. Any pass or replay over
   90 minutes goes to a runner thread through a coordinator brief.

## K2c-1: speed up the built-in solver

Stage 0 shows the bitwise route stays near 1.1x at p = 20 and 1.0x at p = 4. The remaining in-house
gain is algorithmic and moves bits, so K2c-1 is an E component that is not bitwise (plan 2.4,
second bullet), under M1 (b).

### Candidate changes, in prototype order

1. **Active-set cycling.** After a full coordinate sweep, cycle the nonzero coordinates until they
   settle, then run one confirming full sweep. An entering coordinate reopens the full sweep.
2. **Strong rules.**
   - Sequential rule: skip (j, k) at λ_k when |g_jk(λ_{k-1})| < 2λ_k − λ_{k-1}, using the per-class
     gradient for the ungrouped multinomial.
   - Basic rule: where λ_{k-1} or its gradient is undefined, use the basic rule with λ_max (the
     fitted problem's own null gradient). That covers the first penalty below the null gradient on
     a fold fitted on an analysis-sample grid (`ctmle.py:4325-4334`), the derivative pair solved
     cold, and `L1Logistic`'s one-value grid.
   - Violator check: after convergence, every skipped coordinate's KKT condition is checked, and
     violators are added and re-solved.
3. **F-ordered local designs.** Use local F-ordered design copies in `_hessian_parts` and
   `_cd_class` only (never `_Problem.z`).
4. **Fewer objective evaluations.** `_descend` accepts the unit step on the quadratic model's
   predicted decrease, and evaluates the objective only to backtrack.

The bitwise micro changes of stage 0 are kept only if they pay for themselves at the public-fit
level.

### Gate (stage 1, before implementation)

- **Measurement.** The median of five alternating in-process runs per variant, threads 1, on the
  baseline and the prototype. The path share s of the public fit is measured on the baseline.
- **Projection.** The projected public-fit ratio is `1 / (1 − s (1 − 1/r))`, where r is the
  measured path ratio.
- **Margin.** It must clear each acceptance threshold below by 10%, the margin plan 2.2 needs at
  the K2 pilots' SDs.
- **p = 4.** At p = 4, the path is 35 to 38% of the 100k lasso fit (comparison-plan.md "Penalized
  path"). A fit ratio of 1.10 therefore needs a path ratio of 1.31 to 1.35, and stage 0 suggests
  p = 4 will not get there.
- **Claim placement.** If p = 4 does not clear its projection, the primary claim moves to the
  p = 20 public fit (P1 below), and p = 4 becomes a nonregression cell.
- **Dropping and withdrawal.** Any change slower at p = 4 is dropped. If no change set clears the
  fit-level projection at any p, the non-bitwise changes are withdrawn before any replay. Only
  bitwise changes that pay for themselves would then remain; if none do, K2c-1 is withdrawn, and
  the packet says so.

### Numerical contract

- **KKT.** Every penalty still meets `KKT_TOLERANCE = 1e-10` under the unchanged `_kkt`.
- **Unchanged paths.** `L1ConvergenceError` (when it fires and its text), the null-gradient
  shortcut and `_mle` are bitwise or unchanged, as stated above.
- **No new refusal.** On every witness fixture, the candidate raises exactly where the baseline
  raises.

### Acceptance cells

Plan 2.2 pairs from a 5-pair pilot. The thresholds are fixed now.

- **P1 (primary):** a public lasso fit, default grid, at 100k with p = 20 (the probe law plus 16
  noise covariates, `lasso_default:p=20`). The lower bound of baseline over K2c-1 must be at least
  1.10.
- **P2:** the path alone at n = 66,667, p = 20, lower bound at least 1.40. This is the gate's
  projection for P1 plus margin.
- **N1:** the p = 4 lasso fit (`lasso_default`) at 100k, and the 10k p = 4 lasso fit. The upper
  bound of K2c-1 over baseline must be at most 1.05 at 100k and 1.10 at 10k. Incremental stage RSS
  at most 1.05 (20 MiB floor).
- **N2:** the derivative fit at 100k, upper bound at most 1.05.
- **Descriptive:** three-arm lasso at 100k and p = 50.

### Witnesses

- **No new `L1ConvergenceError`.** On each fixture, refusal status and decisions are compared with
  the baseline. The fixtures:
  - binary, weighted (lognormal weights), three-class;
  - near-collinear (two columns with correlation 0.999);
  - quasi-separated;
  - a rare arm (2% of rows);
  - a constant column on one fold;
  - zero weights on some rows;
  - a class absent from a fold, which must refuse as today;
  - p > n (grid ratio 1e-2);
  - a grid ending at 0.
- **Predicted probabilities** within the stage-1 tolerance on all fixtures. Coefficients within
  1e-8 on binary well-conditioned fixtures only.
- **Strong rule.**
  - Positive control: on a fixture, the rule discards at least one coordinate that is active at the
    solution.
  - Mutation control: with the violator check removed, the solver raises `L1ConvergenceError`
    after `_MAX_ROUNDS` on that fixture.
- **Active set.** `_cd_class` is tested directly. On exit, the quadratic subproblem's own
  optimality residual is below its threshold, on a fixture built so that a coordinate enters only
  after the active set settles. With the confirming sweep removed, this direct test fails, even
  though the outer loops would repair the final fit.
- **Invariants.** The invariant witnesses above, the δ witness and its positive control.
- **R glmnet comparator.** The R glmnet comparisons in `tests/unit/test_ctmle_sequence_witness.py:130-170`
  (binary, weighted, multinomial) stay green.

### Replay (plan 2.4)

These validation-grid rows read `_solve`. The implementer confirms the list against
`tests/canonical/` manifests and `docs/technical-reference/method-evidence/validation-grid.md`
before the baseline pass.

| grid row | studies | cells |
| --- | --- | --- |
| C-TMLE candidate sequences (`validation-grid.md:48`) | `canonical_ctmle_sequences.py`, `ctmle_sequence_properties.py` | the lasso cells, including the `multi_arm` pair (three-class path); and the `binary_learners` cells, whose `PropensityArrays` come from `L1Logistic(penalty=...)` fits (`canonical_ctmle_sequences.py:766-797, 828-835`) |
| Patience on the cross-validated C-TMLE path (`validation-grid.md:97`) | `canonical_option_patience.py`, `option_patience_properties.py` | lasso under patience; the `lc2_learners` stream (`_option_patience_laws.py:388`) |
| C-TMLE derivative rows | `canonical_ctmle_derivative.py`, `ctmle_derivative_laws.py`, `ctmle_derivative_properties.py`, `ctmle_derivative_dr_pilot.py` | every cell |

- **Penalty 0 and the sensitivity refit.** These stay bitwise by the `_mle` invariant. No
  registered study runs the omitted-variable bound on a lasso C-TMLE fit.
- **Keys.** The keys are the δ near ties from the baseline pass, plus a fixed random 50 keys per
  study.
- **Isolation.** Both arms refit under the 2.2 isolation rule.
- **What must match.** Exact keys, counts, the M1 table's discrete outputs and statuses, and
  estimates and SEs within the stage-1 tolerances.
- **Near-tie flips.** A near-tie flip regenerates that study under the normal rule. It is not a
  defect.

## K2c-2: optional glmstar accelerator

### Option and surface

- **Keyword.** `l1_solver="builtin"` (default) or `"glmstar"`, named for what runs.
- **Explicit activation.** Installing the extra changes nothing by itself.
- **Where it appears.** `CTMLE.__init__`; `CollaborativeTMLEMethod` (field and both translations
  in `estimator_kwargs`, `methods.py:1651-1748`).
- **Applicable strategies.** The keyword applies to `strategy="lasso"`, and to
  `strategy="derivative"` without `treatment_candidates`.
- **Refusal elsewhere.** A constructor check modelled on the `lambdas=` check
  (`ctmle.py:2476-2479`) refuses `"glmstar"` everywhere else with `ValueError`: greedy, ordered,
  discrete, learners, outcome adaptive, and derivative with `treatment_candidates`.
  `_selector_only_overrides` is not used.
- **`SurvivalCTMLE`.** It refuses the keyword, with a row in its refusal table
  (`longitudinal/collaborative.py:1871-1880`, `tests/unit/test_survival_ctmle.py:1002-1027`).
- **M11 option-table row.** Its behaviour elsewhere is the `ValueError` above (an inapplicable
  setting, so no roadmap id). The sweep test pins it.

### Extra, lock and tooling

- **The extra.** `cleverly[glmstar]` is `glmstar>=0.7.1`, a floor only. It is not in `all`, because
  it is GPL-2.0-only and about 390 MB. Follow `contributing.md#add-an-optional-dependency`.
- **Lock check before adding it.** Inspect glmstar's requirement bounds (statsmodels, coxdev,
  scatter-smooth, modelmatrix, narwhals and others). If they would hold back versions in
  `uv.lock`, declare a uv `conflicts` entry.
- **Typing.** A targeted mypy ignore for the untyped import.

### Import, identity and availability

- **When it loads.** Imported lazily, only when a fit runs with `"glmstar"`. Availability is checked
  at fit time, not at construction, so a pickled result fitted with the option loads anywhere and
  refuses only on a refit.
- **Identity.** glmstar installs the module `glmnet`, as python-glmnet does. The adapter checks
  `importlib.metadata.version("glmstar")` and that the imported module's file belongs to that
  distribution.
- **Errors.** Missing package, wrong distribution or a version below the floor raise
  `CapabilityError` with a `RefusalReason` and the install command, registered in
  `tests/unit/test_refusal_codes.py`.
- **Workers.** With `n_jobs > 1`, each worker process pays the import.

### Adapter contract

- **Objective.** The same objective: mean weighted negative log-likelihood plus λ‖b‖₁, intercept
  unpenalized.
- **Inputs.**
  - standardized columns `_Problem.z`, `standardize=False`;
  - weights normalized to mean 1;
  - positive penalties below the null gradient, in one warm-started call;
  - pinned controls `FastNetControl(thresh=1e-14, maxit=10**8, fdev=0.0, devmax=1.0)`.
    glmnet's defaults stop a path early on `fdev` and `devmax`, and `maxit` is set so iteration
    caps never truncate a path the built-in solver would finish.
- **Multinomial.** glmstar's ungrouped multinomial (`MultiClassNet(grouped=False)`), mapped to
  cleverly's symmetric parametrization. Every returned array's shape and class order are asserted;
  `coefs_` is `(n_lambda, p, K)`, unlike its docstring.
- **Left to the built-in solver.** Penalties at or above the null gradient keep the built-in null
  fit (bitwise), and penalty 0 keeps `_mle` (bitwise).
- **Polish.** Every returned penalty is checked with the built-in `_kkt`. Above 1e-10, the built-in
  `_solve` polishes from glmstar's point. The survey saw this on 11 to 12 of 99 binary penalties
  and on all 99 three-class penalties.
- **Refusal equality.** If a penalty's polish from glmstar's point does not reach 1e-10, that path
  reruns with the built-in warm start before any refusal. So `L1ConvergenceError` fires exactly
  when the built-in solver would raise it, with the same text.
- **Fallback.** Falls back to the built-in solver for the path only on these declared numerical
  outcomes:
  - glmnet's non-convergence code;
  - a path shorter than the grid;
  - non-finite output;
  - the polish failure above.

  A fallback emits a `UserWarning` and is recorded. Import errors, identity mismatch, `TypeError`,
  `AttributeError` and shape mismatches raise, with the glmstar version and the install command.

### Record, summary and support

- **Record.** `CTMLESelection` (lasso) and `CTMLEDerivativeFit` (derivative) gain three fields:
  - `l1_solver`, the solver requested;
  - `l1_polished`, a tuple per branch: penalties re-solved by the polish, summed over every path
    the branch fits (outer folds, or nested inner folds plus the full-training fit);
  - `l1_fallbacks`, a tuple per branch: the number of paths that fell back, with the reasons in a
    separate field.

  Under `repeats=`, these describe the first draw, as K2b's fields do. They are serialized with the
  record.
- **Summary.** It prints a note only when a fallback occurred. Library bookkeeping stays out
  (contributing.md "Write a summary", rule 3).
- **Assessment caches.** Assessment cache keys read the new keyword; the implementation confirms
  this with a test.
- **Support (M12-style decision, stated now).** `l1_solver` does not enter the support key. A
  glmstar fit inherits the lasso and derivative rows on the strength of the decision-equivalence
  replay below. Any near-tie flip is reported in the option's evidence and documentation. If the
  replay finds a flip outside δ, this decision is reopened before merge.

### Mode

E, opt-in, not bitwise, under M1 (b).

- The default rows are unchanged by construction, because the default is `"builtin"` and the extra
  does not change it.
- The M1 table, the tolerances section and the replay apply with `l1_solver="glmstar"` as the
  candidate arm, over the lasso and derivative cells only, since the option does not reach
  `L1Logistic`.
- Both replay arms and the timing run in one venv with the extra installed.

### Acceptance cells

The built-in arm is the K2c-1 head, or main if K2c-1 is withdrawn. Thresholds come from the same
projection: the survey's 3.7x path ratio at p = 4, with the polish, on a 35 to 38% share gives about
1.34 to 1.38 against main's solver and about 1.28 against a 1.3x K2c-1 solver.

- **G1:** `lasso_default` at 100k, built-in over glmstar, lower bound at least 1.20.
- **G2:** the path alone at p = 20, lower bound at least 2.0.
- **N1 (time):** the 10k p = 4 lasso fit, upper bound at most 1.10.
  - The glmstar import (about 1.3 s) is a separate stage marker, `import_l1`, timed and reported
    beside the fit.
  - The fit stage is timed after the import, because a user pays the import once per process.
- **N1 (memory):** incremental fit-stage RSS at most 1.05 (20 MiB floor), with the import's
  resident cost (pandas, statsmodels, matplotlib) reported separately in `import_l1` and declared
  as the option's fixed cost.
- **N3:** the three-arm lasso at 100k, upper bound at most 1.10, because the multinomial path
  polishes every penalty (survey: 1.9x overall, so a loss is possible on another law).
- **Descriptive:** derivative at 100k, weighted lasso, p = 50.

### Witnesses

These run only where glmstar is installed: a test module skipped without it.

- **CI.** One CI job installs the extra and runs the module at both the locked and the latest
  resolution, as the 3.13 test row does for other libraries (`.github/workflows/ci.yml:100-109`).
  It runs on `ubuntu-latest`, `windows-latest` and `macos-latest`. Windows and macOS run the KKT
  and refusal witnesses only; the timing claim stays Linux.
- **Fixtures.** No new `L1ConvergenceError` on the K2c-1 fixture list; refusal status equal to the
  built-in solver's on each.
- **Mapping mutation controls.** Each must fail the pre-polish KKT:
  - unit weights on a weighted fixture;
  - a row permutation of the weights;
  - flipped class labels;
  - raw instead of standardized columns;
  - the penalty scaled by n;
  - the multinomial coefficient axes swapped, on a fixture with p different from K.
- **Identity.** The identity check refuses a stand-in `glmnet` module.
- **Fallback.**
  - An injected non-convergence code falls back, warns and is recorded.
  - An injected `AttributeError` raises instead of falling back.
- **Determinism.** Three runs of the glmstar arm are bitwise equal. The plan also records whether
  its C++ core starts threads and which variable controls them.
- **R glmnet comparator.** The R glmnet comparisons of `test_ctmle_sequence_witness.py:130-170`,
  run on the glmstar arm.
- **Refusal sweep.** The `ValueError` sweep over inapplicable strategies, and the `SurvivalCTMLE`
  table row.

### Documentation

- **Extra and its license.** `README.md:46` and `docs/getting-started/installation.md:17`.
- **Data-scientist page.** `docs/user-guide/methods-learners.md` near line 167: when to turn the
  option on, and that results agree with the built-in solver to the KKT tolerance, not bitwise.
- **Technical reference.** `docs/technical-reference/collaborative-tmle.md` gets the contract,
  polish, fallback, record fields and the support decision.
- **Docstrings.** numpydoc entries for the keyword on `CTMLE` and `CollaborativeTMLEMethod`.
- **Checks.** `python -m tests.prose` with the ledger, and `nox -s docs`.

## Order, PRs, study impact, rollback

- **Order.** Stage 1 (gate and tolerances) comes first. Then K2c-1, then K2c-2 on top, so the polish
  and fallback use the faster built-in solver. One PR each, merged on green, with a post-merge
  check.
- **K2c-1 study impact.** None if the replay holds. Otherwise the studies whose decisions moved
  regenerate under the normal rule.
- **K2c-2 study impact.** None on default rows. The option's evidence is its replay.
- **Rollback.** Either PR reverts alone. K2c-2's keyword, record fields and extra leave with it.

## Rev 2 changes (design review 1)

| finding | fix in rev 2 |
| --- | --- |
| 1 thresholds against gate | gate stated as projected public-fit ratio with 10% margin and a named measurement; P1 moved to p = 20, p = 4 is N1 at 1.05; P2 1.40 |
| 2 G1 too high | G1 1.20 from the projection |
| 3 `_mle` bitwise claim | `_mle` keeps private copies of its helpers; hash witness |
| 4 null-gradient shortcut | invariants section, witness and F-order mutation control |
| 5 M1 list incomplete | M1 table with every comparison and what the replay requires |
| 6 δ witness, tolerance, near ties | tolerances section: measured, 10x, committed before replay; assertion and positive control; baseline margin pass |
| 7 reader table | corrected: full derivative grid with 0, pair with 0, `L1Logistic` reader |
| 8 replay list | adds `binary_learners`, `lc2_learners`; names the option-patience studies; K2c-2 list limited to lasso and derivative |
| 9 mutation controls that cannot fail | mapping mutations glmnet cannot absorb; `_cd_class` tested directly; strong-rule control expects the refusal |
| 10 hard cases, refusal equality | fixture list; built-in rerun before refusal under the option |
| 11 broad fallback, missing controls | declared fallback outcomes only; pinned controls; shape and order assertions; warning; locked and latest CI |
| 12 refusal route, surface | constructor check like `lambdas=`; facade; `SurvivalCTMLE`; `CTMLEDerivativeFit` |
| 13 support label | stated: not in the key; inherits on the replay |
| 14 N1 memory | import as its own stage marker with its RSS reported; workers note |
| 15 F-order evidence | `proto-first-run.log` |
| 16 strong-rule edges | basic rule with λ_max at the named edges; per-class form |
| 17 coefficient tolerance | probabilities primary; 1e-8 on binary well-conditioned only |
| 18 polish rates | both rates; three-arm cell is N3 at 1.10 |
| 19 record details | sums per branch, fallback fields, repeats, summary note, cache keys, availability at fit |
| 20 docs | pages named |
| 21 lock and mypy | lock check, conflicts entry if needed, mypy ignore |
| 22 R glmnet witness | reused on both subparts |
| 23 replay environment | one venv with the extra |
| 24 glmstar determinism | three-run check and thread variable |
| 25 platforms | Windows and macOS CI rows for the witnesses |
| 26 error classes | `ValueError` and `CapabilityError` stated |
| 27 value name | `"glmstar"` |
| 28 KKT witness phrasing | "no new `L1ConvergenceError`" |
| 29 mode | stated |
| 30 baseline if K2c-1 withdrawn | stated |
