# X106 part K2c comparison plan: the penalized L1 path

Rev 3.1, 2026-11-19 (rev 3 of 2026-11-18 plus the text fixes of [design review 3](K2c-design-review-3.md):
K2c-1 READY, K2c-2 REVISE on two text-only majors, all twelve findings adopted below; the reviewer
asked for text fixes only, so no fourth review). Rev 3, 2026-11-18. Rev 2 adopted every finding of [design review 1](K2c-design-review.md) (14
major, 12 minor, 4 nit). Rev 3 adopts every finding of [design review 2](K2c-design-review-2.md)
(6 major, 9 minor, 1 nit; both REVISE) and narrows K2c-1 to bitwise changes, the route
recommended to Eric on a decision card after review 2 (section "Scope of K2c-1"). The tables at
the end map each finding to its fix. Owner (implementation): cloud thread "Speed up C-TMLE candidate search".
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
| `strategy="derivative"` with a declared `lambdas=` pair (`ctmle.py:3515-3516, 3530`) | `penalty_path` on the pair | when the pair ends at 0 (`_mle`) | yes | yes |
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
p = 6. The kept set (cached design and cached squares, `take_sq`) gave 0.99x at p = 4 and 1.07x
at p = 20; with the dropped transposed copy, 1.11x at p = 20. The cached design alone was slower
than main in both binary cells (one run of three each), so the gain may come from the squares
alone (`proto.log`; review 3 finding 4).

**Layout moves bits.** Plain fancy indexing (`z1[:, cols]`) returns an F-ordered design. In the
first prototype run that design was 1.19x (`take`) and 1.42x (`take` with cached squares) faster at
p = 20, and not bitwise (`proto-first-run.log`, recorded from that run's output). `_Problem.z` is already F-contiguous (`_l1_logistic.py:359`;
review 2 finding 2), so its columns in `_cd_class` are contiguous and a transposed copy buys
nothing; only the stacked design in `_hessian_parts` changes layout. Review 2 found that
C-ordering `z` breaks the null-gradient shortcut in 48 of 50 seeds and changes `_null_gradient`'s
bits in 189 of 200. `proto-first-run.log` is a transcription of the first run's console output;
the variant that produced it is the `take` variants of `proto.py` with `z1[:, cols]` in place of
`take(axis=1)`.

## Invariants both subparts keep bitwise

- **What must not change.** `_Problem.z`, `_standardization`, `_null_gradient`,
  `default_penalty_grid` and `check_penalty_grid` stay bitwise. Layout changes are confined to
  local copies inside the solver helpers.
- **Why.** The null-gradient shortcut at `grid[0]` (`_l1_logistic.py:684`) fires only because
  `grid[0]` (`:317-322`) and `_Problem.null_gradient()` are the same arithmetic.
- **Witness.** `grid[0] == _Problem(...).null_gradient()` bitwise on binary, weighted and
  three-class in-sample fixtures.
- **Mutation control.** C-ordering `_Problem.z` (it is F-contiguous today) must fail that witness,
  asserted over a seeded set of 20 fixtures (review 2 found 48 of 50 seeds fail).
- **`_mle` stays bitwise.** Under route (a) every change is bitwise by its own witness, so `_mle`
  calls the shared helpers (review 3 checked `_mle` with the cached design, binary and
  multinomial, bitwise). Private copies return only under route (b). A
  fast-suite witness compares `_mle`'s output bitwise at run time against a frozen test-side
  copy of today's `_mle` and helpers on binary, weighted and three-class fixtures, so a library
  upgrade moves both sides alike (CLAUDE.md: tests tolerate library rounding changes). The
  baseline-against-head hash of the same fixtures goes in the acceptance evidence only.
- **What `_mle` staying bitwise covers.** The penalty-0 candidate of every lasso path, the
  sensitivity refit, and derivative pairs that end at 0 keep their bits.

## Decisions fed by the path (M1)

Each decision below is either bitwise or under the δ contract (M1 (b)). The replay requires every
discrete output in the third column to be exact.

| decision | code | replay requires |
| --- | --- | --- |
| null-gradient shortcut | `_l1_logistic.py:684` | bitwise by the invariant above |
| active-set membership `coef != 0.0`, unioned over folds into the record's `path` | `_l1_logistic.py:116-120`, `ctmle.py:4754`, `:4663` | exact, except near-tie coordinates inside the active-set δ, which are counted and reported |
| the indexed path's argmin in every pass, and its stop | `ctmle.py:5309-5311` | exact `selected` and `stopped_at` |
| the final step's argmin | `ctmle.py:4830-4832` | exact `final` |
| the patience counter | `ctmle.py:5059-5135` | exact `stopped_at` |
| `cv_penalty`'s first minimum and the derivative pair | `_l1_logistic.py:796`, `:799-823` | exact chosen index and pair |
| the KKT acceptance and the refusal | `_l1_logistic.py:700-712` | exact refusal status and text |
| `_mle`'s internal KKT tests | `:591-593`, `:608` | bitwise by the invariant above |

**Active-set boundary (glmstar arm).** A coordinate on the boundary `|gradient| = λ` can be exactly
zero under one solver and of order 1e-12 under the other, both within KKT 1e-10. On the boundary
fixture, every coordinate with margin above the active-set δ has the same membership in both arms,
and a coordinate inside δ is a near tie, counted and reported (tolerances step 5). Such near-tie
membership flips are the reported kind under the support decision, not a reopen. K2c-1 is bitwise
and needs none of this.

## Tolerances, margins and δ (declared in stage 1, before any replay)

This section applies to the glmstar arm (K2c-2). Under the recommended scope K2c-1 is bitwise and
needs none of it; if Eric chooses the algorithmic rewrite, it applies to K2c-1 as well.

1. **Margins, in each decision's own units.**
   - Risks, `cv_penalty` risks and final-step losses: the gap to the runner-up.
   - Active-set membership: `λ − |g_j|` for a zero coefficient, `|b_j| · c_j` for a
     nonzero one, where `c_j = Σ v_i z_ij²` is the `_cd_class` column scale at the solution for
     that class (`_l1_logistic.py:419-422`), so both sides are in gradient units and one δ serves
     (review 3 finding 6).
   - The patience counter: the gap between the new score and the best score.
2. **Where margins come from.** The record holds `cv_risk` along the reported path and the chosen
   indices, not pass-level argmins, final-step losses, patience comparisons or fold active sets
   (`ctmle.py:1232-1300`). The margin pass runs a test-only instrumented copy of the baseline arm.
   It records its HEAD plus the instrumentation patch's hash, and its outputs must equal the
   uninstrumented baseline bitwise on five keys per study before its margins are used. The pass
   also reproduces the committed rows of the keys it refits (testing-strategy.md, runtime row).
3. **Measure the perturbation on the glmstar arm as merged** (adapter, controls and polish, on the
   built-in arm's head; a later adapter change reruns this). Measure it on the fixtures and on a
   pilot of ten keys per replayed study (excluded from the replay set), and take the larger.
   Quantities split in two (review 3 finding 1):
   - δ for decision margins comes only from quantities at fixed decisions: probabilities,
     gradients, risks and `cv_penalty` risks at each grid index, and final-step losses at the
     baseline's selected index.
   - The estimate and SE tolerances come only from pilot keys whose every discrete decision agrees
     between the arms. A pilot key with a flip sets no tolerance; it is classed by step 7 like a
     replay key and reported. `k2c-stage1/tolerances.md` states this in its header.

   The quantities measured:
   - predicted probabilities (the primary measure; the module already compares predictions under
     K > 2, `_l1_logistic.py:19-21`);
   - the gradient at the solution, for the active-set δ (the KKT contract bounds it near 2e-10);
   - risks, `cv_penalty` risks, final-step losses;
   - estimates and SEs.
4. **Set δ and the tolerances.** Each δ and each tolerance is 10 times the largest measured change
   in its own units. They are committed in `k2c-stage1/tolerances.md` before the replay. Plan 2.1's
   1e-12 default does not apply, and testing-strategy.md asks that a replay tolerance be declared
   before fitting (`:108`).
5. **The δ witness asserts.** Every decision whose margin exceeds δ agrees exactly, active-set
   membership included. Boundary coordinates inside δ are near ties. A positive control, a fixture
   with a constructed near tie (one in risk units and one at the active-set boundary), proves the
   counter sees a tie. The objective gap is reported in ulps, not tested. A 1e-8 coefficient check
   applies to binary well-conditioned fixtures only.
6. **Keys.** The replay set is the δ near ties from the margin pass, plus 50 keys drawn at random
   (seed stated) from the cells that read the path. Every cell of the derivative studies reads it,
   through `cv_penalty` or the declared pair (`canonical_ctmle_derivative.py:315`). A pass or replay over 90 minutes goes to a
   runner thread through a coordinator brief.
7. **Outcomes.**
   - A flip with margin inside δ is a near tie, reported in the option's evidence.
   - A flip with margin above δ, or an estimate or SE outside tolerance with no flip, is REVISE: a
     defect to explain before merge.

## Scope of K2c-1 (rev 3)

Both design reviews found the algorithmic rewrite of rev 2 costly to evidence:
- an instrumented margin pass and a replay over about eight studies;
- an active-set contract that is likely to see flips, so studies would likely regenerate;
- a projected public-fit gain that clears 1.10 only at p = 20, with none at the usual p = 4.

After review 2, Eric was asked on a decision card to choose among:
- **(a) exact changes only, glmstar first** (recommended);
- **(b) the full algorithmic rewrite**;
- **(c) glmstar only.**

Rev 3 is written for (a). If Eric picks (b), rev 2's K2c-1 section comes back with review 2's
findings 1 to 4 and 10 to 15 fixed, and goes to a third review. If he picks (c), K2c-1 is withdrawn
and the packet records why.

## K2c-1: exact speedups of the built-in solver (mode E, bitwise)

- **Changes.** These are the stage-0 bitwise changes that touch the hot paths:
  - a cached `[1, z]` read with C-ordered `take(axis=1)` in `_hessian_parts`, replacing
    `np.column_stack`; the binary index is `[0] + [j + 1 for j, _ in active]`, the multinomial
    index `[0] * K + [j + 1 for j, _ in active]` (K ones columns, as today; review 3 checked this
    form bitwise on three- and four-class paths);
  - a cached `z**2` for the coordinate scales in `_cd_class`.

  The transposed-column copy is dropped, since `z` is F-contiguous already. Stage 1 times each
  change alone and together (five-run medians); a change is kept only if it does not slow the set
  at p = 4 or p = 20 beyond run-to-run noise. The packet reports the memory the caches add (about
  two copies of `z` per live problem). Further bitwise
  candidates found in stage 1 may join only if they pass the same bitwise witness. Every change
  keeps every intercept, coefficient, KKT value and refusal bitwise. The invariants section (the
  null-gradient shortcut and `_mle`) holds by construction.
- **Gate.** The changes ship only if they pay at the public-fit level. Stage 1 measures the median
  of five alternating in-process runs per arm at threads 1:
  - P1, the `lasso_default:p=20` fit at 100k;
  - the path share s.

  The projected ratio `1 / (1 − s (1 − 1/r))` must clear P1's threshold of 1.10 by 10%, the margin
  plan 2.2 needs at the K2 pilots' SDs. The nonregression cells are not subject to the margin; they
  only must not regress. Stage 0 measured a 1.07 to 1.11x path ratio at p = 20, which projects to
  about 1.03 to 1.05. **The expected outcome is withdrawal**, recorded in the packet with the
  stage-1 numbers. If the gate is cleared, the acceptance cells are:
  - P1 (lower bound at least 1.10);
  - N1: `lasso_default` at 100k and 10k, upper bound at most 1.05 and 1.10, with incremental RSS
    at most 1.05 (20 MiB floor);
  - every pair bitwise, as in K2a.
- **Study impact.** None (bitwise). No replay.
- **Witnesses.**
  - Equality with the frozen test-side copy of today's helpers on the K2c-2 fixture list, plus
    three- and four-class fixtures.
  - A deterministic work guard: with `np.column_stack` inside `_l1_logistic` wrapped by a counter,
    a small path calls it once per `_Problem` (the cache build), and `z**2` is built once per
    `_Problem`. Positive control: the baseline helpers swapped back in call `column_stack` once
    per `_hessian_parts` call (review 3 finding 5).
  - The invariant witnesses.
  - The R glmnet comparisons of `tests/unit/test_ctmle_sequence_witness.py:130-170`.
  - Fast tests that pin lasso outputs stay green unchanged, since outputs are bitwise.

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
- **`SurvivalCTMLE` detail.** `_settings_refusal` refuses point keywords with
  `getattr(self, name) is not None`. The new default is `"builtin"`, so the keyword gets its own
  check (refuse unless `"builtin"`), its own test, and the facade's longitudinal translation
  (`methods.py:1704-1730`) passes it.
- **`PER_ARM_PARAMETRIC_OPTIONS`** (`ctmle.py:703-706`) gains `l1_solver: lambda v: v == "builtin"`,
  since the per-arm stack is `strategy="oat"`; `tests/unit/test_oat_per_arm_support.py` checks
  completeness.
- **Internal solver argument.** `penalty_path` and `cv_penalty` take a private `solver=` argument
  (default the built-in solver), which the strategies pass and the glmstar test module uses to run
  the R glmnet witness on the glmstar arm.
- **M11 option-table row.** Its behaviour elsewhere is the `ValueError` above (an inapplicable
  setting, so no roadmap id), pinned by a test beside the selector-only precedent in
  `tests/unit/test_refusal_codes.py:385`.

### Extra, lock and tooling

- **The extra.** `cleverly[glmstar]` is `glmstar>=0.7.1`, a floor only. It is not in `all`, because
  it is GPL-2.0-only and about 390 MB. Follow `contributing.md#add-an-optional-dependency`.
- **Lock check, with a stop rule.** Before adding the extra, inspect glmstar's requirement bounds
  (statsmodels, coxdev, scatter-smooth, modelmatrix, narwhals and others) and lock with it. If they
  would hold back any library that cleverly or its `all` extra uses, stop and report to Eric
  before adding it. No uv `conflicts` entry is used, since conflicting extras could not be
  installed with `dev`, `all` or the replay venv.
- **Typing.** The ignore names both mypy codes, `import-not-found` (the typecheck job runs without
  glmstar) and `import-untyped` (where it is installed).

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
    caps never truncate a path the built-in solver would finish. `dfmax` and `pmax` (or glmstar's
    equivalents) are pinned to at least p + 1, so the p > n fixture tests the adapter, not the
    fallback; the witness asserts no fallback there (review 3 finding 10).
- **Multinomial.** glmstar's ungrouped multinomial (`MultiClassNet(grouped=False)`), mapped to
  cleverly's symmetric parametrization. Every returned array's shape and class order are asserted;
  `coefs_` is `(n_lambda, p, K)`, unlike its docstring.
- **Left to the built-in solver.** Penalties at or above the null gradient keep the built-in null
  fit (bitwise), and penalty 0 keeps `_mle` (bitwise).
- **Polish.** Every returned penalty is checked with the built-in `_kkt`. Above 1e-10, the built-in
  `_solve` polishes from glmstar's point. The survey saw this on 11 to 12 of 99 binary penalties
  and on all 99 three-class penalties.
- **Refusal, one direction guaranteed.** If a penalty's polish from glmstar's point does not reach
  1e-10, that path reruns with the built-in warm start before any refusal. So the option never
  refuses where the built-in solver succeeds, and refuses with the same text when both fail. The
  converse is not guaranteed: glmstar's point plus the polish can converge where the built-in warm
  start exhausts `_MAX_ROUNDS`. Such a fit is a discrete change, compared on the fixtures and
  reported in the replay under the support decision's reopen rule.
- **Fallback.** Falls back to the built-in solver for the path only on these declared numerical
  outcomes:
  - glmstar's non-convergence signal: stage 1 records which observable it gives (an error code,
    a warning or an exception), and the adapter names that one;
  - a path shorter than the grid;
  - non-finite output;
  - the polish failure above.

  A fallback emits a `UserWarning` and is recorded. Import errors, identity mismatch, `TypeError`,
  `AttributeError` and shape mismatches raise, with the glmstar version and the install command.

### Record, summary and support

- **Record.** `CTMLESelection` (lasso) and `CTMLEDerivativeFit` (derivative) gain `l1_solver`
  (the solver requested), `l1_polished` (penalties re-solved by the polish), `l1_fallbacks` (paths
  that fell back) and `l1_fallback_reasons`.
  - On `CTMLESelection` the counts are tuples per branch, summed over every path the branch fits
    (outer folds, or nested inner folds plus the full-training fit).
  - On `CTMLEDerivativeFit`, which has no branches, they hold one entry per training set aligned
    with `penalties` (`ctmle.py:1707-1712`). Each entry counts that set's inner-fold `cv_penalty`
    paths and its pair path.

  Under `repeats=`, these describe the first draw, as K2b's fields do. They are serialized with the
  record.
- **Summary.** It prints a note only when a fallback occurred, through a new code in `NOTE_CODES`
  and its template in `NOTE_TEXTS` (contributing.md "Write a summary", rule 1). Library
  bookkeeping otherwise stays out (rule 3).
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

### Replay (plan 2.4)

The implementer confirms these against `tests/canonical/` manifests and
`docs/technical-reference/method-evidence/validation-grid.md` before the margin pass. The arms are
built-in and glmstar on the same head. Keys, margins and outcomes follow the tolerances section.

| grid row | studies | cells |
| --- | --- | --- |
| C-TMLE candidate sequences (`validation-grid.md:48`) | `canonical_ctmle_sequences.py`, `ctmle_sequence_properties.py` | the lasso cells, including the `multi_arm` pair (three-class path) |
| Patience on the cross-validated C-TMLE path (`validation-grid.md:97`) | `canonical_option_patience.py`, `option_patience_properties.py` | lasso under patience |
| C-TMLE derivative rows | `canonical_ctmle_derivative.py`, `ctmle_derivative_properties.py`, `ctmle_derivative_dr_pilot.py` | every cell that reads the path |

The `binary_learners` and `lc2_learners` cells read `L1Logistic`, which the option does not reach,
so they are out of K2c-2's replay.

### Acceptance cells

The built-in arm is the K2c-1 head, or main if K2c-1 is withdrawn (the expected case). Thresholds
come from the projection `1 / (1 − s (1 − 1/r))`. The survey's 3.7x path ratio at p = 4, with the
polish, on a 35 to 38% share gives about 1.34 to 1.38 against main's solver.

**Stage-1 gate for K2c-2.** On the built-in arm's head, measure s and the glmstar path ratio (median
of five alternating in-process runs, threads 1). The projected G1 must clear 1.20 by 10%, the same
margin rule as K2c-1 (review 2 finding 14). If it does not, G1 may be lowered before any pilot, with
the reason recorded, to the stage-1 projection divided by 1.10 but never below 1.10. If the
projection is below 1.21, stop and report to Eric with the numbers before continuing, since his
decision assumed a material speedup (review 3 finding 8).

- **G1:** `lasso_default` at 100k, built-in over glmstar, lower bound at least 1.20.
- **G2:** the adapter's whole path call at p = 20 (null fits, KKT check and polish included) against
  `penalty_path` on the same grid, lower bound at least 2.0.
- **N1 (time):** the 10k p = 4 lasso fit, upper bound at most 1.10.
  - The glmstar import (about 1.3 s) is a separate stage marker, `import_l1`, timed and reported
    beside the fit.
  - The fit stage is timed after the import, because a user pays the import once per process.
- **N1 (memory):** incremental fit-stage RSS at most 1.05 (20 MiB floor), with the import's
  resident cost (pandas, statsmodels, matplotlib) reported separately in `import_l1` and declared
  as the option's fixed cost.
- **N3:** the three-arm lasso at 100k, upper bound at most 1.10, because the multinomial path
  polishes every penalty (survey: 1.9x overall, so a loss is possible on another law).
- **Descriptive:**
  - a new harness case `derivative_cv` (derivative with `lambdas=None`, so it runs `cv_penalty`)
    at 100k; the existing `derivative` case uses a declared pair and never reaches it;
  - weighted lasso;
  - p = 50.

### Witnesses

These run only where glmstar is installed: a test module skipped without it.

- **CI.** One job, `glmstar`, runs the module on `ubuntu-latest` at the locked resolution and at
  `resolution: latest`.
  - **Installing two extras.** `.github/actions/setup-env` installs one extra, so it gains a list
    input (`uv sync --locked --extra dev --extra glmstar`).
  - **Windows path.** It also gains a Windows branch that puts `.venv\Scripts` on the path. The
    module could instead run under `uv run`.
  - **Other platforms.** `windows-latest` and `macos-latest` rows run the KKT, mapping and refusal
    witnesses only. They are the repository's first non-Linux jobs, so the PR states their added CI
    minutes and keeps the whole run under the 1.5 h budget. The timing claim stays Linux.
  - **Details.** The list input feeds both the locked and the `resolution: latest` sync steps. The
    non-Linux rows run locked only; `macos-latest` is arm64, which has a wheel. The job has its own
    `timeout-minutes: 30` and is not a required check until it has run green on main.
- **Fixtures.** On each fixture: no `L1ConvergenceError` where the built-in solver succeeds, and
  refusal status and decisions compared with the built-in solver. The fixtures:
  - binary, weighted (lognormal weights), three-class;
  - near-collinear (two columns with correlation 0.999);
  - quasi-separated;
  - a rare arm (2% of rows);
  - a constant column on one fold;
  - zero weights on some rows;
  - a class absent from a fold, which must refuse as today;
  - p > n (grid ratio 1e-2);
  - a grid ending at 0.
- **Correct adapter, positive bounds.** Before the polish, max KKT is at most 1e-8 on the binary and
  weighted fixtures and at most 1e-7 on the three-class fixture, and the polish re-solves at most
  25% of penalties on binary fixtures. The exact numbers are set in stage 1 from measured values,
  before the tests are written. The polish count bound is also the deterministic work guard plan
  2.2 asks for.
- **Mapping mutation controls.** Each must push the pre-polish max KKT to at least 1e-6 (a right
  mapping that stops early shows 1e-9 to 1e-6, a wrong one 1e-3 to 1e-1, SURVEY.md):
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

- **Order.**
  1. Stage 1: the K2c-1 gate, the K2c-2 gate and the K2c-2 positive bounds.
  2. K2c-1, only if its gate clears, as a bitwise PR.
  3. The K2c-2 tolerances and margin pass.
  4. K2c-2.

  One PR each, merged on green, with a post-merge check.
- **K2c-1 study impact.** None (bitwise).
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

## Rev 3 changes (design review 2)

| finding | fix in rev 3 |
| --- | --- |
| 1 K2c-1 gate and nonregression margin | K2c-1 narrowed to bitwise changes; the 10% margin applies to P1 only; nonregression cells must only not regress |
| 2 null-gradient control a no-op | `_Problem.z` is F-contiguous: control C-orders it; stage-0 sentence corrected; transposed copy dropped |
| 3 `_mle` hash witness fragile | run-time comparison with a frozen test-side copy; baseline hash in evidence only |
| 4 replay and tolerances undefined | active-set margin and δ in its own units; instrumented margin pass with patch hash and bitwise check; δ measured on the final change set and a 10-key pilot per study; flip above δ is REVISE; random keys only from cells that read the path |
| 5 vacuous mapping controls | 1e-6 mutation threshold; positive pre-polish KKT and polish-count bounds |
| 6 CI and lock | setup-env list input and Windows path; stop rule instead of conflicts; both mypy codes |
| 7 one-directional refusal | stated, with the converse reported in the replay |
| 8 surface items | `PER_ARM_PARAMETRIC_OPTIONS`, `SurvivalCTMLE` check, private `solver=` argument, M11 test location |
| 9 record and summary | derivative entries per training set; note code and template |
| 10 work guard | polish-count bound (K2c-2); K2c-1 is bitwise |
| 11 derivative case | `derivative_cv` harness case |
| 12 change 4 wording | change removed with the algorithmic scope |
| 13 confirming-sweep residual | removed with the algorithmic scope |
| 14 G1 margin | stage-1 G1 gate with the 10% margin |
| 15 fast tests pinning lasso | K2c-1 bitwise keeps them; K2c-2 leaves the default unchanged |
| 16 transcribed log | stated in stage 0 |

## Rev 3.1 changes (design review 3)

| finding | fix in rev 3.1 |
| --- | --- |
| 1 tolerances absorb flips | δ from fixed-decision quantities only; estimate and SE tolerances from pilot keys with no flip; flipped pilot keys classed and reported |
| 2 boundary paragraph contradicts step 5 | paragraph replaced with step 5's rule for the glmstar arm; M1 `path` column "exact except reported near ties"; withdrawal clause deleted |
| 3 `_mle` copies redundant | dropped under route (a); frozen-copy witness kept |
| 4 stage-0 summary, per-change timing, multinomial form | kept set 0.99x and 1.07x; each change timed alone and together; multinomial index named; three- and four-class fixtures |
| 5 K2c-1 work guard | `column_stack` and `z**2` call-count guard with positive control |
| 6 margin units | nonzero side `|b_j| · c_j` |
| 7 citations | derivative cells all read the path; laws module dropped; declared-pair reader row |
| 8 G1 floor | lowered only to projection / 1.10, never below 1.10; stop and report below 1.21 |
| 9 CI details | both sync steps, non-Linux locked, timeout, not required until green on main |
| 10 non-convergence signal, dfmax/pmax | stage 1 records glmstar's signal; dfmax and pmax pinned; no fallback on p > n |
| 11 G2 scope | whole adapter call |
| 12 "final change set" | stated as the glmstar arm as merged |
| notes | null-gradient control over 20 seeded fixtures; cache memory reported; K2c-2 gate on K2c-1 head if it clears; withdrawal reported to Eric |


## Implementation amendments (K2c-2, 2026-11-19)

Recorded after the [implementation review](K2c-implementation-review.md) (MERGE AFTER FIXES). Each
row says what shipped where the text above says otherwise, and why. The acceptance packet cites
this table.

| plan text | as implemented | why |
| --- | --- | --- |
| a missing extra is a `MISSING_DEPENDENCY` refusal | the loader raises `ImportError` naming `pip install "cleverly[glmstar]"`; a stand-in `glmnet` module without `LogNet` or a release below 0.7.1 (a pre-release or dev build of 0.7.1 counts as below) raises the same way | no such `RefusalReason` exists; the option is an install choice, not a data condition |
| controls `thresh=1e-14` | `thresh=1e-18` | removes almost all polish (binary 0 of 99 polished, max KKT 6.5e-11; three-class 28 of 99, max 1.6e-10); `k2c-stage1/RESULTS.md` records the correction |
| `pmax` pinned to p | `pmax=p+1` | the plan's "at least p + 1" and glmstar's own default |
| fallback reasons nonconvergence, short_path, nonfinite, polish | adds `fatal` (glmstar 0.7.1 logs `jerr > 0` without raising; the adapter reads it) and `absent_class` (glmstar sizes the multinomial by the labels it sees, so a class with no training row cannot be mapped back; checked before glmstar loads) | review findings 8 and 15 |
| margin pass: an instrumented copy covering every decision in the M1 table | the margin pass records the reported-path CV-risk gap of the selected candidate, the derivative CV-risk gaps and every active-set margin. A flip in the final step, the patience stop or the constructed path (accepted steps, candidates, labels) has no measured margin and is classed **REVISE**, never a near tie (`judge.py`, `_measured_flip`) | review finding 3: instrumenting the pass-level argmins, final step and patience counter would need a second copy of the search loop. Classing those flips REVISE is the conservative side: no such flip can pass as a near tie |
| the instrumented copy is checked bitwise against the uninstrumented baseline on five keys per study | the harness wraps `penalty_path` and `cv_penalty` as seen from `ctmle` and returns the original call's output unchanged under the built-in arm, so that arm's outputs equal the uninstrumented baseline by construction; no separate five-key check was run | the wrapper adds no arithmetic to the built-in arm |
| tolerances in `k2c-stage1/tolerances.md` | `k2c-replay/pilot/tolerances.json`, written by `judge.py tolerances` from the fixtures and the pilot (30 keys, all agreeing) before the replay | one machine-read file for the judge |
| replay studies include `ctmle_derivative_dr_pilot.py` | not covered | a design pilot, not a validation-grid row (review finding 15) |
| non-Linux CI rows run the KKT, mapping and refusal witnesses | as planned: Windows and macOS run `TestTheAdapter`, `TestTheLoader` and `TestTheKeyword`; Linux (locked and latest) runs the whole module and the solver rows of the sequence witness | review finding 14 |
| tolerances step 7: an estimate or SE outside tolerance with no flip is REVISE | 1,451 derivative keys (913 binary, 538 three-class) exceeded the estimate or SE tolerance with no decision or active-set flip, by at most 2.6e-6 of a standard error; accepted as explained by the acceptance review; tolerances unchanged | the derivative covariate's mechanism-partner difference amplifies path changes at small penalties, more under outcome misspecification and polish; the 10 derivative pilot keys under-sampled that tail (`K2c-acceptance.md`) |
| the margin pass records every C-TMLE record | three-class records failed to capture in the first pass (acceptance review finding 1); the harness was fixed and the 5,400 three-class keys rerun | `evidence/k2c-replay/run-three-class/` |
