# X106 part K2d design review 1

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K2/K2d-plan.md` rev 1 (2026-11-20). Binding context, not reopened: `rows/X106/plan.md`
rev 3 (2.1 to 2.5, 3.11 K2), `K2c-plan.md` rev 3.1 with its implementation amendments, the
K2c design reviews, `K2c-acceptance.md`, the K2c replay harness (`evidence/k2c-replay/`), the
stage-0 prototype and logs (`evidence/k2d-stage0/`), the review procedure, and cleverly-tmle
`CLAUDE.md` and `docs/development/testing-strategy.md`. Code: cleverly-tmle main `4fca3008`.
Reviewer: Opus design review, 2026-11-20, independent of the implementer's context.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdict

**REVISE.** Counts: **major 5, minor 9, nit 2.**

The algorithm choice is sound, and the stage-0 prototype is more robust than the plan needed to
claim (checks below). The verdict comes from the evidence design. Two pieces of K2c's replay do
not carry over the way the plan says. K2c's harness never measured the `L1Logistic` cells
(finding 1). Its active-set and fixed-decision measurements happen inside one process and do not
exist in a two-worktree replay (finding 2). As written, a K2d replay could pass while a decision
changed in either place. The tolerance cap rests on a false premise and leaves the K2c outcome
problem open (finding 3). The invariant witnesses the plan says "stay" were never written
(finding 4). Three witness controls cannot fire on the prototype as it stands (finding 5). Each fix is a
text change plus a harness or fixture construction. None reopens the algorithm or the mode.

## How the checks were made

Code and file reading, `git diff` in `/home/user/cleverly-tmle`, and short runs of the stage-0
prototype in the project venv (Python 3.13, NumPy 2.5.4, SciPy 1.18.1, threads 1). Scripts are in
the reviewer's scratchpad and are not evidence for the plan; the plan's stage 1 should reproduce
anything it relies on.

- **Margin-pass reuse.** `git diff 69d4eff 4fca3008 -- src/cleverly/learners/_l1_logistic.py`
  changes only the `_warn` import, a docstring, the glmstar branch's polish test
  (`not residual <= KKT_TOLERANCE`, inside `elif penalty in accelerated`) and `_fall_back`.
  `estimators/ctmle.py` changes only an option message and the `l1_solver` docstring. The other
  changed modules are survival and inference code from X6 and X101. The margin pass recorded
  NumPy 2.5.4 and SciPy 1.18.1 (`k2c-replay/run/margins-environment.json`), as in the current venv.
  So the reuse claim (plan:51-58) holds for the C-TMLE path keys, and the stage-1 five-key check is a confirmation.
  It does not cover the cells of finding 1.
- **Prototype at 1m rows.** `pn3.path` on the binary probe law, n = 1,000,000, p = 4, default grid:
  15.6 s, max KKT 7.5e-15, 0 penalties above 1e-14, 327 steps and 228 Gram builds. That is the
  same step count as at 66,667, with no halved step.
- **Line-search halving and strong-rule misses.** Counted as `STATS["objective"] − STATS["iters"]`, which equals
  the number of halved trials for pn3's call pattern. The count was 0 over ten seeds each of the stress
  fixtures quasi, pgtn, collinear and rare on the default grid, and 0 for cold single-penalty fits
  at `grid[60]` and `grid[99]`. Perfectly separable binary, weighted and three-class fixtures
  (n = 500, grid without 0, five seeds each) also gave 0 halvings, with agreement within 3.1e-13
  and no refusal in either solver.
  Coordinates active at the solution but outside the initial working set: 0 of 990 penalties on
  every stress fixture.
- **Quadratic-subproblem exit.** The KKT residual of the subproblem at `_qp`'s exit, over the
  tolerance `_qp` was given (`max(1e-3·KKT, 1e-17)`, pn3.py:187), five seeds per fixture. The
  maximum ratio was 0.0037 (plain), 0.14 (collinear), 7.7e-11 (quasi) and 0.69 (pgtn). On
  three-class it was 1.1, with 0.1% of exits above the tolerance.
- **Four-class.** Ten seeds, n = 2,000, p = 8, default grid, against today's solver. Probabilities
  agree within 6.2e-14 and KKT is at most 9.4e-15. There are 12 class-level membership differences
  and 0 covariate-level ones. Example: one class coefficient is -1.56e-13 in pn3 and exactly 0 in
  today's solver.
- **K2c harness coverage.** `k2c-replay/pilot/project.json` lists `binary_learners` (800 keys)
  and `stream/lc2_learners` (1,600 keys) with `paths: 0`. These are the cells whose propensities come
  from `L1Logistic(penalty > 0)` (`tests/studies/canonical_ctmle_sequences.py:790, 794`,
  `_option_patience_laws.py:388`). The other `learners_*` cells use `LogisticRegression` pipelines
  (`ctmle_sequence_properties.py:235-243`) and do not read the path.

## Findings

### 1. Major. The `L1Logistic` cells are not in the K2c margin pass or replay, so K2d's reuse leaves them unreplayed

The plan's study list includes "the `binary_learners` cells whose propensities come from
`L1Logistic(penalty > 0)`" and "the `lc2_learners` stream" (K2d-plan.md:40-44). It says the K2c
replay covers "every registered cell that reads `penalty_path` or `cv_penalty`" (:38-39). It
does not. K2c's harness wraps `penalty_path` only for calls made inside C-TMLE. An `L1Logistic`
call "runs unchanged and unmeasured" (`k2c-replay/replay.py:10-12, 151-161`). The key set is the
cells whose C-TMLE fit recorded a path (`_path_cells`, `_path_keys`, replay.py:366-383). Both cells
show `paths: 0` in `pilot/project.json`. So they have no margins in `margins.jsonl.gz`, no random
keys, no first key, and none of the 14,861 replayed keys. K2c excluded them on purpose, since
the option did not reach `L1Logistic` (K2c-plan.md:376-377). K2d changes them by default.

Fix: in the K2d harness, wrap `penalty_path` for every caller, or wrap `L1Logistic.fit`, and
record those paths. The cells are cheap: 0.57 and 0.59 CPU-seconds per key in `project.json`,
about 25 CPU-minutes for all 2,400 keys per arm. Replay every key of both cells on both arms, with
no sampling and no margin pass needed beforehand. Take their margins from the baseline arm of the
same run. Correct the sentence at :38-39. Stage 1's list confirmation (:49-50) should compare
against `project.json`'s `paths` column and not only against the manifests.

### 2. Major. Two separate worktrees lose K2c's active-set flip check and its fixed-decision measurements

K2c ran both solvers on the same inputs inside one call. `_measure(fast, slow)`
(replay.py:104-150) recorded `prob_gap`, `grad_gap`, the count of coordinates whose membership
differs (`flips`) and the baseline margin of each flipped coordinate (`flip_margin`). The judge
reads active-set flips only from those path entries (`_flips(b)` in `_agree` and `replay`,
judge.py:110-114, 132-138, 219-226). The records hold no fold-level active sets. `CTMLESelection`
keeps only the union `path`, and `CTMLEDerivativeFit` keeps none (replay.py:209-237).

K2d replaces this with "both arms are separate worktrees running the built-in solver, so the
in-call two-solver measurement of K2c is replaced by the fixed-decision measurements of the
pilot" (K2d-plan.md:85-88). That leaves three gaps:

- In a separate-arm replay nothing writes `flips`, so `_flips(b)` is always 0. A fold-level
  membership flip is then invisible unless it changes the lasso `path` union. On a derivative key
  it is always invisible. The M1 row "fold active sets unioned into `path`" (:81-83) and item 4's
  active-set δ have nothing to act on.
- δ comes "only from quantities at fixed decisions" (:65), meaning gradient and probability
  changes at each path solution. Across two processes the plan does not say how those are paired.
  Calls would have to be matched by order and full coefficient arrays dumped.
- A flip's margin must be the baseline margin of the flipped coordinate. `margins.jsonl.gz` keeps
  only the smallest margin per path (replay.py:118, 129-130), so it cannot supply that margin.

Fix: keep K2c's in-call design. In the candidate arm, wrap `penalty_path` (finding 1's wrapper)
so it also solves the same inputs with the baseline solver, return the new path to the study, and
call `_measure(fast, slow)` unchanged. The baseline solver can be the frozen test-side copy the
witnesses already need, with its file hash recorded, or the baseline worktree's
`_l1_logistic.py` loaded under a private module name. The baseline worktree arm still runs
separately for the rows and records, which keeps plan 2.2's isolation and sentinel rule.
`judge.py` then needs no change in its rules. The `selftest.py` control at :88-89 should plant a
coordinate flip inside one fold path that leaves the `path` union unchanged, and assert that the judge
classes it by its margin.

### 3. Major. The tolerance cap rests on a false premise, and the K2c exceedance problem has no declared resolution

- **The cap's rationale is wrong.** "A measured value above its cap ... would mean the rewrite is
  less accurate against the baseline than glmstar was" (K2d-plan.md:71-74). The caps are K2c's
  declared tolerances (estimate 1.12e-9, SE 2.98e-11; `pilot/tolerances.json`). glmstar itself
  exceeded them on 1,451 keys, with estimate changes up to 7.6e-8 and SE changes up to 5.4e-9
  (`K2c-acceptance.md`, "Totals"). The caps therefore record what an under-sampled pilot saw. They
  do not measure glmstar's accuracy.
- **The comparison is ambiguous.** The text says both "no tolerance may exceed" and "a measured
  value above its cap". These differ by the factor 10.
- **Stratification misses the predictors K2c measured.** The REVISE rate tracked the pair's
  smaller penalty, and also outcome misspecification. Treatment-correct cells ran 10 to 20%
  against about 1% elsewhere, and the pilot held none of them. Three-class multi-arm derivative
  cells and polished paths also ran high (`K2c-acceptance.md`, "Two contributing factors"). The
  plan stratifies by penalty below 1e-4 and three-class only (:66-70). Ten times the maximum of
  about 50 pilot keys is then applied to about 17,000 replay keys. The tail can exceed that bound
  again with no defect.
- **Pilot and replay set overlap.** Pilot keys are "excluded from the replay set" (:70). The
  replay set includes "every key the K2c replay refit" (:79-80). Most small-penalty derivative keys
  are K2c near ties, so the two sets will overlap, and the plan does not say which rule wins.
- **The tolerances are measured on the wrong code.** They are measured in stage 1 on "the
  prototype ported into the module behind a private switch" (:209-210, Order 1). Implementation
  and its review come later (Order 3). K2c review 3 finding 12 set the rule that the perturbation
  is measured on the arm as merged, and a later solver change reruns it.
- **The outcome repeats K2c.** An estimate or SE outside tolerance with no flip is "REVISE: a
  defect to explain" (:97-98), as in K2c. There, 1,451 such keys were accepted afterwards by
  explanation. The plan does not say what explanation would be accepted this time.

Fix:
- State that the cap applies to the declared tolerance (10 times the measured change), and give
  its reason as "K2c's declared tolerance".
- Stratify the pilot by the smaller penalty's band (below 1e-4, 1e-4 to 5e-4, above 5e-4) and by
  the treatment-correct, three-class and cross-fitted derivative cells. Give each stratum a stated
  count.
- Either draw pilot keys from outside the K2c replay set, or state that a pilot key also in that
  set is judged as a replay key, as K2c's flipped pilot keys were.
- Measure the tolerances on the implementation head after implementation review. Rerun them if
  solver code changes before the replay.
- Declare now how an exceedance with no flip is resolved. For example, it is explained only if the
  key's path probability change is within the declared probability δ and its estimate change is
  below a stated fraction of its standard error, such as 1e-6. Anything else is a defect.

### 4. Major. The invariant witnesses that "stay in the fast suite" were never written

The invariants section (K2d-plan.md:195-203) says the null-gradient shortcut witness "and its
C-ordering mutation control (20 seeded fixtures) stay in the fast suite". It also says `_mle` is
checked bitwise "against the frozen test-side copy (`tests/unit/test_l1_glmstar.py` or the module
that holds it today)". Both were K2c-1 witnesses (K2c-plan.md:69-85), and K2c-1 was withdrawn
under its gate (`K2c-acceptance.md`, header; `k2c-stage1/RESULTS.md`). At `4fca3008`, no test
C-orders `_Problem.z`, and no test holds a frozen copy of `_mle`. `test_l1_glmstar.py` reads
`null_gradient()` only to build boundary grids (:102, :661). The shortcut is covered only
indirectly, by `fits[0].constant is not None` in
`tests/unit/test_ctmle_candidate_sequences.py:289-306`.

Fix: say "added". Name the module that will hold them (one module, `tests/unit/test_l1_solver.py`,
could hold the frozen copies of `_mle` and today's path solver together). Write them as K2c
specified: bitwise at run time against the frozen copy on binary, weighted and three-class
fixtures, and a mutation control over 20 seeded fixtures in which at least one fails.

### 5. Major. Three witness controls cannot fire on the prototype as specified

- **Line search.** The plan says that on the quasi-separated fixture "a test hook confirms at least
  one halved step, and removing the halving (unit step forced) fails the contract witness"
  (K2d-plan.md:259-261). The prototype halved no step on that fixture over ten seeds. It also
  halved none on any other stress fixture, on cold single penalties, or on perfectly separable
  binary data. So the positive control fails, and the mutation cannot fail. This is the
  confirming-sweep problem of K2c review 1 finding 9 again.
- **Strong rule.** The positive control needs "a constructed fixture" where the rule leaves out a
  coordinate active at the solution (:251-252). On every stress fixture the rule missed nothing in
  990 penalties, because the grid ratio of about 1.1 makes `2λ − λ_prev` close to inclusive. No
  such fixture exists yet.
- **Quadratic solve.** The witness asserts the subproblem's KKT residual is "below its declared
  threshold" on exit (:255-258), but no threshold is declared. `_qp` stops on step size
  (`big < tol`, pn3.py:134), not on that residual. On three-class, 0.1% of exits have a
  subproblem residual above the tolerance `_qp` was given (maximum 1.1 times). This is K2c
  review 2 finding 13 again: the witness names a residual that the stop rule does not use.

Fix: in stage 1, before tests are written, show each positive control firing on the port.
Record the hook counts in `k2d-stage1/`.
- Line search: test the line-search function directly. From a quasi-separated point, plant a
  direction known to overshoot, such as eight times the Newton direction. Assert that the step
  halves and the objective does not rise beyond the 64-ulp allowance. The mutation (accept the
  unit step) must fail that assertion. Do not tie the control to the path contract.
- Strong rule: commit the constructed fixture and its count.
- Quadratic solve: make the subproblem KKT residual, intercepts included, the stop rule of the
  coordinate sweeps, with the threshold stated (for example `1e-3` of the outer KKT, floor
  `1e-17`). Then the witness tests the rule the code uses.

### 6. Minor. The multinomial sign-fixed solve is accepted without checking the free coordinates, and four-class membership is not identified

pn3 accepts the least-squares solution of the sign-fixed system when its signs agree and the zero
coordinates satisfy their condition (pn3.py:139-153). It never checks that the free coordinates
are stationary. In the symmetric multinomial system, the free block is singular along each
covariate's shift across classes. Wherever the signs of the nonzero class coefficients of one covariate
do not sum to zero, the system is inconsistent, and `lstsq` returns a point that does not solve
it. The outer loop recovers. The plan's text, "as `_polish` does today" (:186-189), does not
cover this. Separately, the four-class check found 12 class-level membership differences at
boundary magnitudes (-1.56e-13 against 0). The solution is not unique for an even number of classes,
yet stage 0 has no four-class fixture.

Fix: accept the sign-fixed solve only when `max |g_free + (H d)_free + λ s_free|` is also within
the subproblem threshold. Add four-class to the stage-1 fixture measurement. For K even, state
that class-level membership is not identified, so the contract compares predictions and the
covariate-level `path`. No registered cell has K = 4.

### 7. Minor. "Any flip inside δ regenerates the study" is broader than plan 2.4 needs

Outcome 2 (K2d-plan.md:94-96) regenerates a whole study for any near-tie flip. Once finding 2 is
fixed, that includes a fold-level class coefficient of 1e-13 against 0 that changes no recorded
output. That would mean a full rerun of `ctmle-derivative`, since the targeted-rerun "unchanged
path" condition fails when every fit changes (`testing-strategy.md`, "Targeted reruns"). Plan 2.4
regenerates when "a discrete decision moves".

Fix: regenerate when a recorded output moves: `selected`, `final`, `stopped_at`, the
constructed `path`, the derivative pair, or a refusal. A fold-level membership flip inside δ,
with every recorded output equal and the rows within tolerance, is a reported near tie, as in
K2c.

### 8. Minor. P1's gate margin is thin, and a partial gate has no rule

P1's projection is 1.36 against the required 1.32 (K2d-plan.md:225-226). It uses a share from one
run per p (`k2c-stage1/RESULTS.md`: "one run each") and the stage-0 path ratio. The production
solver adds work pn3 does not do: the stored `L1Fit.kkt` is recomputed by `_kkt` (:178-179), at
about two more full passes per penalty against roughly 3.3 evaluations and 2.3 Gram builds. A
path ratio of 3.3 instead of 4 projects 1.33. "If no claim clears its projection, K2d is withdrawn"
(:220-221) leaves open what happens when P2 clears and P1 does not.

Fix: measure s at the K2d baseline with three runs, and measure r on the port with `_kkt`
included. State that a primary claim whose projection misses its margin becomes descriptive.
K2d proceeds if at least one primary claim clears, and is withdrawn only if neither does.

### 9. Minor. Memory and the larger sizes are not bounded

Each working-set change copies `z[:, W]` into an F-ordered array (pn3.py:173-175). Each Gram
build allocates a second array of n by (|W| + 1) (pn3.py:79-85). For K > 2, each of the
K(K+1)/2 blocks makes an n by m temporary (pn3.py:90-96). The working set is the active set plus
the strong-rule set, which is larger than the active-only design `_hessian_parts` stacks today.
N1 bounds memory only at p = 4. Plan 2.2's default ladder (300k, 1m) and the procedure's "expected
time and memory dimensions, and what remains expensive" are not addressed. The 1m binary run
above was fine on time.

Fix: make p = 50 at 100k an incremental-RSS nonregression cell (at most 1.05, 20 MiB floor) or a
descriptive cell with a stated expectation. Add descriptive 300k and 1m P1 cells, or state why
they are skipped. Add one sentence on the working-set memory.

### 10. Minor. The cold-start rule in the plan differs from the prototype's, and the polish start is unstated

The plan states the basic strong rule with the null gradient as `λ_prev` (K2d-plan.md:175-177).
pn3 uses `thr = λ` when there is no previous penalty (pn3.py:164), and stage 0's agreement is
for that rule. Below `λ_max / 2`, the basic rule's threshold `2λ − λ_max` is negative, so the
working set is every coordinate. That is correct but does no screening. The glmstar polish
calls `_solve(problem, intercept, coef, penalty)` from glmstar's point (`_l1_logistic.py:760`),
which has no `λ_prev`.

Fix: choose one cold rule and state it. Say that the polish start uses the cold rule, or the
active set plus KKT violators. Say whether `_solve` gains a keyword for `λ_prev`. The claim
"keeps its name and signature" (:168-170) is not needed, because `_glmstar.py` does not call `_solve`.

### 11. Minor. The work guard compares counts in different units, and its bound has no rule

"Full-data passes (linear-predictor evaluations plus Gram builds)" of the new solver are
compared with "O(n) coordinate updates" of the frozen copy (K2d-plan.md:262-265). A Gram build
over |W| columns is |W|(|W|+1)/2 column passes, and an O(n) coordinate update is one. The bound is
"fixed in stage 1" with no slack rule, so it may be set at the measured value.

Fix: count both solvers in one unit, n-length column operations. Set the bound at the stage-1
count times a stated factor, such as 1.25. Keep the 10x positive control on the frozen copy.

### 12. Minor. Harness details the K2d judge inherits

- `_row_changes` zips rows with `strict=True` (judge.py:120), so different row counts raise instead of
  giving REVISE. Row labels (`estimand`, `cell`, `property`) are recorded but not compared.
- K2c's 30 pilot keys were excluded from the margin pass (replay.py:440), so no K2c margin
  covers them. Add them to the K2d replay set.
- Rows carry only estimate and SE. Derived threshold decisions in a study's verdict, such as a
  coverage or rejection indicator at the study's critical value (plan 2.1 M1 "a finding
  threshold"), are not compared. Have the judge report, per replay key, the smallest distance of
  the estimate to the study's interval bound or rejection threshold on the baseline arm, and class
  a flip of that indicator like a decision flip.

### 13. Minor. Procedure fields missing

- **Rollback.** Revert the PR. If a near-tie regeneration merged with it, the revert also restores
  those artifacts, and the plan should say so.
- **Library alternatives.** Cite K2c's survey (`evidence/2026-11-18/k2c-libraries/SURVEY.md`)
  and glmstar as the opt-in compiled path, and say why the default stays pure NumPy and SciPy.
- **Runner thread.** The replay, about 15,000 keys on two arms plus in-call baseline solves, is
  well over 90 minutes, so it goes to a runner thread (plan 2.2). Order step 4 does not say so.
- **Determinism.** Three runs of the new solver must be bitwise equal in one process, as K2c
  stage 0's `determinism.py` checked for the baseline. The Gram path through SciPy's `dsyrk`
  should be included.
- **Docs.** Add `nox -s docs` to the docs bullet (CLAUDE.md).

### 14. Nit. The glmstar transitivity argument holds only on keys with no K2d flip

Item 7 (K2d-plan.md:99-105) adds the two bounds, which is sound when the K2d replay has no flip on
a key. Where K2d has a near-tie flip, glmstar against the new solver is not established on that
key. The reference's sentence "Over 14,861 replayed study replicates ..."
(`docs/technical-reference/collaborative-tmle.md:356-363`) describes the earlier built-in solver.
Fix: name the solver that replay compared against, and rerun the glmstar arm on any key K2d
flips.

### 15. Nit. Name the basis for not regenerating

`testing-strategy.md:72` says a change to a nuisance prediction path regenerates every row that
evaluates the path. K2d relies on plan 2.4's replay exception (:91-93). The packet and PR should
cite plan 2.4 by name, and record the selected studies and the replay as `testing-strategy.md:81`
asks. `_MAX_ROUNDS` also goes with `_solve` (:173-174 names only three constants).

## What holds

- Mode E under M1 (b), with no fallback to the old algorithm and no compatibility code, follows
  CLAUDE.md. Refusal parity is checked in both directions on the fixtures and in the replay's
  `same_refusal` rule.
- Reusing K2c's margin pass for the C-TMLE path keys is valid (checks above), apart from the
  cells of finding 1 and the 30 pilot keys of finding 12.
- The frozen-copy contract witness tolerates floating library versions: both arms move together,
  and the 1e-10 probability tolerance is about 500 times the stage-0 maximum. The 1e-12 KKT
  assertion is tighter than the 1e-10 contract and 100 times the stage-0 maximum. That is
  acceptable as a regression witness.
- pn3's stop rule reads the full KKT residual over every coordinate. Its caps end in the
  `_kkt` acceptance test, so a cap can only produce today's refusal. Zero weights, constant
  columns, p > n, separable binary data at positive penalties and 1m rows all behaved.
- G3's docs consequence and the decision card for Eric are proportionate.

## Model level

I agree that no step needs Opus high. The algorithm is standard, and the open work is
specification. Findings 1 to 3 should be settled in rev 2 of the plan, not left to the implementer,
because they decide whether the replay can detect a changed decision. A rev 2 that adopts these
findings should get a second Opus medium review of the replay and tolerance sections only.
