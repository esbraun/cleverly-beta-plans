# X106 part K2c design review 2

Stage: **plan review, second round** (procedure "Review the plan before implementation").
Reviewed: `rows/X106/K2/K2c-plan.md` rev 2, against design review 1
(`rows/X106/K2/K2c-design-review.md`). Binding context, not reopened: `rows/X106/K2/comparison-plan.md`,
`rows/X106/plan.md` rev 3 (2.1, 2.2, 2.4, M11, 3.11 K2), the review procedure, and the owner's
fixed decisions (the library owns the path's scaling; an optional glmstar extra, GPL-2.0-only; the
built-in solver also gets faster). Evidence read: `evidence/k2c-stage0/` (`proto.py`, `proto.log`,
`proto-first-run.log`) and `evidence/2026-11-18/k2c-libraries/SURVEY.md`, plus the K2 harness
`evidence/2026-11-18/child.py`. Code: cleverly-tmle main `1231ef9`. Reviewer: Opus design review,
2026-11-18.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| subpart | verdict | gating findings |
| --- | --- | --- |
| K2c-1, faster built-in solver | REVISE | new 1, 2, 3, 4 |
| K2c-2, optional glmstar accelerator | REVISE | new 4, 5, 6 |

Counts of new findings: **blocker 0, major 6, minor 9, nit 1.**

Rev 2 fixes most of review 1 faithfully, and its reader table, M1 table, surface inventory, extra
and fallback contract are now right against the code. What remains is narrower than in round 1,
but four of the six majors are witnesses or gates that cannot do their job as written: one
mutation control is a no-op on the current code (new 2), one witness would fail on a library
upgrade with no real change (new 3), the adapter's mutation controls have no threshold that the
correct adapter passes (new 5), and the gate's margin rule contradicts its own nonregression cells
(new 1). Each fix is a text change plus a stated threshold or construction; none reopens the design.

## How the checks were made

Code reading at `1231ef9` and three short correctness checks in the project venv (Python 3.13,
NumPy 2.5.4), with no timing. glmstar is not installed, so nothing here runs it.

- **Layout of `_Problem.z`.** For C-ordered and F-ordered inputs `x`, and for row-indexed copies
  `x[rows]`, `_Problem(...).z.flags` reports `F_CONTIGUOUS = True` and `C_CONTIGUOUS = False`.
  The boolean column mask `x[:, self.used]` (`_l1_logistic.py:359`) returns an F-ordered array,
  and the broadcast arithmetic keeps it.
- **Which layout change breaks the shortcut.** Over 50 seeds (n = 4,000, p = 10, lognormal
  weights), `default_penalty_grid(x, a, w)[0] == _Problem(x, a, w, 2).null_gradient()` holds in
  50 of 50. With `problem.z = np.asfortranarray(problem.z)` it still holds in 50 of 50 (a no-op).
  With `problem.z = np.ascontiguousarray(problem.z)` it fails in 48 of 50. Over 200 seeds at
  n = 5,000, p = 20, C-ordering changes `_null_gradient`'s bits in 189 cases and F-ordering in 0.
- **The equality itself** holds on binary, three-class, unit and lognormal-weight fixtures (60 of
  60 at n = 3,000, p = 20).

## Review-1 findings

| # | review-1 finding | status | note |
| --- | --- | --- | --- |
| 1 | thresholds against the gate | partly fixed | projection formula, measurement and claim placement adopted; the margin rule and P2 are not coherent (new 1) |
| 2 | G1 too high | fixed | G1 1.20; margin note in new 14 |
| 3 | `_mle` bitwise claim | partly fixed | private copies are sound; the recorded-hash witness breaks under floating versions (new 3) |
| 4 | null-gradient shortcut | partly fixed | invariant and witness right; the mutation control cannot fail (new 2) |
| 5 | M1 list incomplete | fixed | every row checked against the cited lines |
| 6 | δ, tolerances, near ties | partly fixed | measured, 10x, declared before replay; active-set margin, margin instrumentation, transfer to study scale and the K2c-1 outcome of a flip outside δ are open (new 4) |
| 7 | reader table | fixed | `ctmle.py:3505-3533`, `_l1_logistic.py:781-796, 804, 861-863`, `omitted_variable.py:1152` confirmed |
| 8 | replay list | fixed | `canonical_ctmle_sequences.py:766-797, 824-832` and `_option_patience_laws.py:382-394` confirmed |
| 9 | mutation controls that cannot fail | partly fixed | strong-rule control now right; the adapter's mapping controls have no usable threshold (new 5); the `_cd_class` residual is undefined (new 15) |
| 10 | hard cases, refusal equality | partly fixed | fixture list complete; the refusal guarantee under the option is one-directional (new 7) |
| 11 | fallback, controls | fixed | |
| 12 | refusal route, surface | partly fixed | right route and facade; three surface items missing (new 8) |
| 13 | support label | fixed | consistent with the explicit options allowlist (`_support.py:345-363`) |
| 14 | N1 memory | fixed | the harness must import glmstar before the fit stage; implementation note |
| 15 | F-order evidence | fixed | `proto-first-run.log` is a transcription of console output (nit 16) |
| 16 | strong-rule edges | fixed | |
| 17 | coefficient tolerance | fixed | |
| 18 | polish rates | fixed | |
| 19 | record details | partly fixed | the derivative record has no branches, and the summary note needs a note code (new 9) |
| 20 | documentation | fixed | `README.md:43-46`, `installation.md:17`, `methods-learners.md:165-170` confirmed |
| 21 | lock and mypy | partly fixed | the `conflicts` fallback is unsound for this repository (new 6) |
| 22 | R glmnet witness | fixed | needs an internal solver argument on `penalty_path` (new 8) |
| 23 | replay environment | fixed | depends on new 6 |
| 24 | glmstar determinism | fixed | |
| 25 | platforms | partly fixed | the CI action is not portable to Windows (new 6) |
| 26 | error classes | fixed | |
| 27 | value name | fixed | |
| 28 | KKT witness phrasing | fixed | |
| 29 | mode | fixed | |
| 30 | baseline if K2c-1 withdrawn | fixed | |

Fixed 19, partly fixed 11, not fixed 0.

## New findings

### 1. Major (K2c-1). The gate's margin rule contradicts the nonregression cells, and P2 is not derived from the share it depends on

- **Margin on every threshold.** "It must clear each acceptance threshold below by 10%"
  (K2c-plan.md:169-170). Applied to N1 (upper bound at most 1.05) and N2 (at most 1.05), it asks
  for a projected fit ratio of candidate over baseline at most 1.05 / 1.10 = 0.955, that is a 4.7%
  speedup at p = 4. Stage 0 measured 0.99x to 1.0x at p = 4 for every bitwise variant
  (`proto.log` lines 1 to 4), and the plan itself expects p = 4 not to move (K2c-plan.md:171-175).
  Read literally, the gate withdraws K2c-1 even when it is a clean win at p = 20 and neutral at
  p = 4.
- **P2 is fixed before the share it depends on.** P2's 1.40 is "the gate's projection for P1 plus
  margin" (K2c-plan.md:196-197), but the share s at p = 20 is not measured yet (K2c-plan.md:166).
  The required path ratio moves a lot with s. For a P1 fit ratio of 1.10 x 1.10 = 1.21, s = 0.40
  needs r = 1.77, s = 0.55 needs r = 1.46, and s = 0.70 needs r = 1.33. So 1.40 can sit below what
  P1 needs, and then a candidate that passes P2 fails P1.
- **Conditional claim placement against a fixed P1.** The gate says the primary claim "moves to"
  p = 20 if p = 4 does not clear (K2c-plan.md:174-175), but the acceptance cells already fix P1 at
  p = 20 and N1 at p = 4 (K2c-plan.md:193-200). The two texts disagree on what happens when p = 4
  does clear.
- **"Slower at p = 4" is undefined.** "Any change slower at p = 4 is dropped"
  (K2c-plan.md:176) gives no measure or noise allowance, so a point estimate inside run-to-run
  noise (the p = 20 baseline itself ran 6.67 s and 7.40 s in the two stage-0 runs) drops changes
  at random.

Fix: apply the 10% margin to the primary claim only (P1, and P2 if kept as a claim). For N1 and
N2, require that the projected ratio sit at or below 1.00 with the pilot SD sizing of plan 2.2,
which is what a nonregression bound needs. Measure s at p = 20 on the baseline in stage 1, then
derive P2 from P1's threshold with margin and write the number into `k2c-stage1/` before the
pilot, or drop P2 as a claim and keep it descriptive. Delete the conditional claim placement, since
the cells already decide it. Define "slower at p = 4" as a projected p = 4 fit ratio whose
five-run median exceeds 1.02 (or another stated bound), measured with the change set it would join.

### 2. Major (K2c-1). The null-gradient mutation control is a no-op, because `_Problem.z` is already F-ordered

The plan's mutation control is "F-ordering `_Problem.z` must fail that witness on at least one of
the fixtures" (K2c-plan.md:81-82), and stage 0 says "F-ordering `z` changes the null gradient's
bits in 179 of 200 seeds" (K2c-plan.md:70). At `1231ef9`, `_Problem.z` is built as
`(x[:, self.used] - center[used]) / scale[used]` (`_l1_logistic.py:359`), and the boolean
column mask returns an F-contiguous array for C- and F-ordered inputs alike (checks above).
`np.asfortranarray` on it changes nothing: the witness held in 50 of 50 seeds under that
mutation. The layout change that breaks the shortcut is C-ordering (48 of 50 seeds; 189 of 200 in
`_null_gradient`). So the control as written cannot fail, and the stage-0 sentence has the
direction inverted. `default_penalty_grid` builds its `z` the same way (`_l1_logistic.py:317`), so
the invariant itself is sound.

This also changes candidate change 3. "Local F-ordered design copies in `_hessian_parts` and
`_cd_class`" (K2c-plan.md:155-156): `_cd_class` already reads contiguous columns `z[:, j]` of an
F-ordered `z` (`_l1_logistic.py:410, 433`), so a copy there is an n by p allocation per call
for nothing. Stage 0's `take_sq_f` variant (`proto.py:97`, `np.ascontiguousarray(self.z.T)`) is
likewise a copy of what is already contiguous, which is consistent with its bitwise result and its
null gain. The layout that matters is the stacked `[1, z_active]` design in `_hessian_parts`,
which `np.column_stack` builds C-ordered today (`_l1_logistic.py:482, 488`).

Fix: make the mutation control C-order `_Problem.z` (`np.ascontiguousarray`). Because whether a
layout change moves bits depends on the BLAS kernel, assert over a set of seeded fixtures that at
least one fails rather than pinning one seed, so a different BLAS on the latest-resolution row
does not make the control pass vacuously. Correct the stage-0 sentence. Restate change 3 as an
F-ordered stacked design in `_hessian_parts` (and its `_polish` caller) only, and record the
layout facts as part of the invariant: `_Problem.z` stays as built.

### 3. Major (K2c-1). The `_mle` witness compares against hashes recorded on the baseline, which breaks when library versions float

Keeping private copies of `_mle`'s helpers is sound. `_mle` reads `problem.objective`
(`_l1_logistic.py:572, 586, 597`), `_hessian_parts` (`:575`), `problem.kkt` and so `_kkt` and
`_smooth_gradient` (`:591-593, 608`), `_moved`, `_bounded`, `null_start` and the `_Problem` arrays.
It starts cold from `null_start` (`:568`), never from the path's warm start, so its output is a
function of `_Problem` alone. With `_Problem`, `_kkt`, `_moved` and `_bounded` unchanged and the
two copies byte-identical to today's code, `_mle` is bitwise in any one environment.

The witness, though, "hashes `_mle`'s output ... against hashes recorded on the baseline"
(K2c-plan.md:84-86). A hash of floats from `lstsq`, matrix products and `expit` depends on the
NumPy, SciPy and BLAS build. The 3.13 CI row installs the newest releases (`ci.yml:95-109`), and
CLAUDE.md requires that a test "tolerate rounding changes from library versions and fail only on a
real change". A recorded-hash test would turn red on a NumPy release with no change to cleverly,
and it would also differ between Linux and the macOS and Windows rows K2c-2 adds.

Fix: in the fast suite, compare `_mle`'s output bitwise with a test-side frozen copy of the
baseline `_mle` and its helpers, both computed at run time in the same process, on binary,
weighted and three-class fixtures. Put the baseline-versus-head hash comparison in the acceptance
evidence, where both arms share one venv. Add a comment on `_mle_hessian_parts` and
`_mle_objective` that they are frozen for that witness.

### 4. Major (both). The replay and tolerance sections leave four things undefined that decide whether a replay can pass

- **Active-set membership has no margin and no δ.** The M1 table requires exact `path` tuples
  (K2c-plan.md:98), and the boundary fixture "must show the same active set, or the plan's claim
  of exact `path` tuples is withdrawn" (K2c-plan.md:108-110). δ is defined for risks, losses,
  probabilities, estimates and SEs (K2c-plan.md:114-123), all in loss or probability units.
  Membership is decided by `coef != 0.0` (`_l1_logistic.py:120`), whose margin is in gradient
  units (`lambda - |g_j|` for a zero coefficient) or coefficient units (`|b_j|` for a nonzero
  one). With no margin there, the baseline pass cannot find active-set near ties, and a flip in the
  replay cannot be classed as a near tie or a defect. The withdrawal clause names no replacement
  contract. A fixture built to sit within 1e-12 of the boundary will very likely flip under any
  solver change, so the clause is close to certain to fire.
- **Margins are not on the record.** `CTMLESelection` holds `cv_risk` along the reported path and
  `selected`, `final` and `stopped_at` (`ctmle.py:1232-1300`), but not the pass-level argmins of
  each branch (`ctmle.py:5305-5315`), the final step's losses (`ctmle.py:4829-4832`), the
  patience counter's comparisons, or the fold-level active sets. The baseline pass must
  instrument the baseline arm to read them, and plan 2.2's isolation rule (sentinel, recorded
  HEAD, refusal on mismatch) does not say how instrumented code is allowed in an arm.
- **Fixture-measured δ may not transfer.** δ and the estimate and SE tolerances are 10 times the
  largest change "on its fixtures" (K2c-plan.md:114-123). The replayed studies run other laws, n
  up to the study sizes and p up to the study designs, and the held-out risk responds to a
  coefficient perturbation to first order, so the study-scale perturbation can exceed the
  fixture-scale one by more than 10x with no defect. The δ is also measured per candidate change
  (K2c-plan.md:114), while the replay runs the combined change set.
- **No outcome for a flip outside δ under K2c-1.** K2c-2 reopens its support decision on such a
  flip (K2c-plan.md:345); K2c-1 says only that near-tie flips regenerate (K2c-plan.md:251-252).
  It does not say what a flip with margin above δ, or an estimate outside tolerance with no flip,
  means.

Fix: define the active-set margin (`lambda - |g_j|` for zero coefficients, `|b_j| * sqrt(column
scale)` for nonzero ones) and its δ from the measured gradient perturbation, which the KKT
contract bounds at about 2e-10; then let the boundary fixture assert that every coordinate with
margin above that δ agrees, and treat boundary coordinates inside it as near ties. State that the
margin pass runs a test-only instrumented copy of the baseline arm, records its HEAD plus a patch
hash, and checks that its outputs equal the uninstrumented baseline bitwise on a few keys. Measure
δ and the tolerances on the final change set, on the fixtures and on a pilot of about ten keys per
replayed study (excluded from the replay set), and take the larger. State for K2c-1 that a flip
with margin above δ, or an estimate outside tolerance, is REVISE (a defect to explain), not a
regeneration. Also require the baseline pass to reproduce the committed rows of the keys it
refits (testing-strategy.md's runtime row), and draw the random 50 keys only from cells that read
the path (the derivative study's declared-learner cells do not, `canonical_ctmle_derivative.py:315`).

### 5. Major (K2c-2). The mapping mutation controls have no threshold that the correct adapter passes, and the polish hides a wrong mapping

"Each must fail the pre-polish KKT" (K2c-plan.md:387). Against `KKT_TOLERANCE = 1e-10`, the
correct mapping already fails: the survey's binary max is 5.3e-10 (11 of 99 penalties need the
polish) and the three-class max is 1.2e-8 on all 99 penalties (SURVEY.md, benchmark table and
"Other checks"). So every control passes without the mutation, and the multinomial axis-swap
control is vacuous. The survey separates the cases clearly: a right mapping that stops early shows
1e-9 to 1e-6, a wrong one 1e-3 to 1e-1 (SURVEY.md, "How the objectives were mapped").

There is also no test that the correct adapter is correct. The polish runs the built-in `_solve`
from glmstar's point (K2c-plan.md:311-313), and a polish that fails reruns the built-in path
(K2c-plan.md:314-316), so a wrong mapping still yields KKT-accepted outputs. It would show up only
as a slower fit and a large `l1_polished` count, which no witness reads.

Fix: give the controls a stated threshold between the ranges (for example, pre-polish max KKT at
least 1e-6 under each mutation). Add the positive side: on the correct adapter, pre-polish max KKT
at most 1e-8 on the binary and weighted fixtures and at most 1e-7 on the three-class fixture, and
a polish count at most a stated share of the penalties on binary fixtures (for example 25%). Set
the exact numbers in stage 1 from the measured values.

### 6. Major (K2c-2). The CI and lock plan does not fit the repository's workflow

- **One extra per job.** The composite action installs a single extra:
  `uv sync --locked --extra "${EXTRA}"` (`.github/actions/setup-env/action.yml`, "locked" step).
  The glmstar job needs `dev` (pytest, `pyproject.toml` `dev` extra) and `glmstar`. The
  `packages:` input would install glmstar outside the lock, so the "locked" row would not be
  locked.
- **No Windows path.** The action adds `$PWD/.venv/bin` to `GITHUB_PATH`. On Windows the venv's
  executables are in `.venv\Scripts`, so pytest would not be found. No job in `ci.yml` runs on a
  runner other than `ubuntu-latest` today.
- **The `conflicts` fallback.** "If they would hold back versions in `uv.lock`, declare a uv
  `conflicts` entry" (K2c-plan.md:277-279). Extras declared as conflicting cannot be installed
  together, so a conflict with `dev` or `all` (both of which hold every shared library) would make
  the extra uninstallable in the test job and in the replay venv that plan 2.2 builds with
  `uv sync --locked --extra all` (plan.md 2.2). If glmstar's bounds bind a dependency of the core
  package itself (numpy, scipy, scikit-learn, narwhals, joblib), no conflicts entry can resolve it.
- **mypy.** The typecheck job runs on the `dev` extra without glmstar, so the lazy import reports
  `import-not-found` there and `import-untyped` where glmstar is installed.

Fix: extend `setup-env` to accept several extras (or add `--extra glmstar` in a job-specific
step) and to put the right venv directory on the path on Windows, or run the module with
`uv run`. Replace the conflicts fallback with a stop rule: if glmstar's requirement bounds would
hold back any library that cleverly or its `all` extra uses, report to the owner before adding
the extra. Make the latest row use the action's `resolution: latest` with the extra included.
Name both mypy error codes in the ignore.

### 7. Minor (K2c-2). The refusal guarantee under the option holds in one direction only

"So `L1ConvergenceError` fires exactly when the built-in solver would raise it"
(K2c-plan.md:315-316). The rerun makes the option never raise where the built-in solver
succeeds. The converse fails: glmstar's point plus the polish can reach 1e-10 at a penalty where
the built-in warm start exhausts `_MAX_ROUNDS` (`_l1_logistic.py:617-622`), and then the option
fits where the default refuses. The M1 table requires exact refusal status (K2c-plan.md:103).
Fix: state the one-directional guarantee, keep the fixture comparison (it would catch the other
direction on the fixtures), and say that a fit that succeeds under the option where the default
refuses is a discrete change reported in the replay, under the support decision's reopen rule.

### 8. Minor (K2c-2). Three surface items are missing from the inventory

- `PER_ARM_PARAMETRIC_OPTIONS` (`ctmle.py:703-706`) must list every constructor option of `CTMLE`,
  and `tests/unit/test_oat_per_arm_support.py` fails otherwise. `l1_solver` needs an entry
  (`lambda v: v == "builtin"`, since the per-arm stack is `strategy="oat"`, which refuses the
  option).
- `SurvivalCTMLE._settings_refusal` refuses point keywords with `getattr(self, name) is not None`
  (`longitudinal/collaborative.py:1871-1880`). The new keyword's default is `"builtin"`, not
  `None`, so it needs its own test, and the facade's longitudinal translation
  (`methods.py:1704-1730`) must pass it.
- The R glmnet witness calls `l1.penalty_path` directly
  (`tests/unit/test_ctmle_sequence_witness.py:140, 157`), and the derivative reader goes through
  `cv_penalty`. Running the witness "on the glmstar arm" needs an internal solver argument on
  `penalty_path` and `cv_penalty`, which the plan does not state.

Fix: add the three items, and name the test that pins the M11 row (the selector-only precedent is
`tests/unit/test_refusal_codes.py:385`; `test_sweep_coverage.py` sweeps fit kinds, not options).

### 9. Minor (K2c-2). Record and summary details that do not match the code

`CTMLEDerivativeFit` has no branches: its per-unit fields are per training set, in sample one
(`penalties`, `cv_risk`, `ctmle.py:1707-1712`). "A tuple per branch" (K2c-plan.md:331-334)
should read "one entry per training set, aligned with `penalties`", counting the inner-fold
`cv_penalty` paths and the pair path of that set. The summary note on a fallback needs a code in
`NOTE_CODES` and a template in `NOTE_TEXTS` (contributing.md "Write a summary", rule 1). Fix:
state both.

### 10. Minor (both). No deterministic work guard in the fast suite

Plan 2.2's last bullet: "where the change is about work or memory, a deterministic guard (a call
count, an operation count, or a `tracemalloc` peak bound at a small n that the baseline would
exceed by a wide factor)". K2c-1 is about work. Fix: add a count guard, for example coordinate
updates or objective evaluations per path at p = 20 on a small fixture, set below the baseline by a
wide factor; for K2c-2, the polish-count bound of new 5 serves.

### 11. Minor (K2c-1). N2's derivative cell is not named, and the harness's `derivative` case never runs `cv_penalty`

The K2 harness maps `derivative` to `lambdas=[.1, .01]` (`evidence/2026-11-18/child.py`, the
strategy block), a declared pair with no cross-validation. The reader table says the derivative
fit's dominant path cost is `cv_penalty` on the 101-penalty grid (K2c-plan.md:32), which only
`lambdas=None` runs (`ctmle.py:3508-3528`). Fix: define N2 as the derivative fit with
`lambdas=None` at 100k (a new harness case), and keep the declared-pair case descriptive.

### 12. Minor (K2c-1). Candidate change 4 is self-contradictory as worded

"`_descend` accepts the unit step on the quadratic model's predicted decrease, and evaluates the
objective only to backtrack" (K2c-plan.md:157-158). The code cannot know whether to backtrack
without the objective, and its stop rule reads the realized decrease `current - value`
(`_l1_logistic.py:466-469`). Without an objective value the loop loses monotonicity and its stop
test. Fix: say what replaces them, for example computing the objective from the `eta` that the
next `_cd_class` call builds anyway (`_l1_logistic.py:453`), which saves one `z @ coef` per
step without dropping the test.

### 13. Minor (K2c-1). The confirming-sweep witness names a residual that does not exist yet

"The quadratic subproblem's own optimality residual is below its threshold" (K2c-plan.md:224-227).
Today `_cd_class` stops on step size, `largest < 1e-9` (`_l1_logistic.py:439`), not on a
residual. Fix: define the residual (the subproblem's KKT residual over all coordinates, intercept
included) and its threshold, and check that the baseline `_cd_class` meets it on the fixture, so
the control fails only because the confirming sweep is gone.

### 14. Minor (K2c-2). G1's margin is thinner than the margin K2c-1 is held to

The projection gives about 1.28 against a 1.3x K2c-1 solver (K2c-plan.md:360-362), and G1 is 1.20,
a margin of 6.5% where K2c-1's gate demands 10%. The polish is 0.55 s of the 0.97 s glmstar arm at
p = 4 (SURVEY.md), and it runs K2c-1's `_solve`, so the K2c-2 ratio also moves with K2c-1. K2c-2
has no stage-1 gate of its own. Fix: add a stage-1 projection for G1 on the K2c-1 head, with s
measured there, and apply the same margin rule as new 1, or state why a thinner margin is accepted.

### 15. Minor (K2c-1). Fast tests that pin lasso outputs are not audited

K2c-1 moves the bits of every positive-penalty fit. Fast tests that build lasso or derivative fits
(`test_ctmle_candidate_sequences.py`, `test_ctmle_derivative_strategy.py`, `test_patience.py`,
`test_option_patience_witness.py`, `test_ctmle_search_counts.py` and others) may compare selections
or values exactly. Fix: list in stage 1 which of them assert exact floats or selections on
positive penalties, and say how each is kept (a δ-aware assertion, or a fixture away from ties),
so the implementation does not loosen them after the fact.

### 16. Nit. `proto-first-run.log` is a transcription, and the variant that produced it is gone

The file says it was "recorded from the run's console output" and `proto.py` now holds the
`take(axis=1)` variant only. Keep the sentence, and add the one-line diff of the first-run variant
(`z1[:, cols]` in place of `take`) to the file so the number can be rerun.

## Implementation notes for when the subparts reach READY

- The K2c-2 timing harness must import glmstar in its own `import_l1` stage before the fit stage,
  for both arms or for the glmstar arm with the built-in arm's matching marker, so the fit stage
  is comparable.
- Confirm that glmstar exposes glmnet's error code (`jerr`) before relying on "glmnet's
  non-convergence code" as a fallback trigger; if it does not, name the observable that replaces it.
- With `fdev = 0` and `devmax = 1.0`, glmnet can still stop on `dfmax`/`pmax` when p > n; check the
  defaults glmstar passes and set them to p so a p > n fixture does not fall back routinely.
