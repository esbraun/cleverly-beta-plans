# X106 part K2d design review 2

Stage: **plan review, second pass**. This pass covers only the replay and tolerance sections.
Reviewed: `rows/X106/K2/K2d-plan.md` rev 2 (2026-11-20). In scope: "Mode and replay rule" items 1
to 7 (K2d-plan.md:30-163), and the parts of "Gates", "Witnesses" and "Order" those items depend on.
Checked against:
- the K2c harness and its records (`evidence/k2c-replay/`: `replay.py`, `judge.py`, `selftest.py`,
  `pilot/`, `run/`, `run-three-class/`);
- `K2c-acceptance.md`;
- X106 `plan.md` 2.1, 2.2 and 2.4;
- cleverly-tmle at `4fca3008` (`git show` blobs; the baseline worktree `/tmp/claude-0/wtsv_4fca3008`).

Reviewer: Opus design review, 2026-11-20, independent of the implementer's context.

## Verdict

**REVISE.** Counts: **major 3, minor 5, nit 3.**

Rev 2's main design is sound. Finding 1 of review 1 is closed by measuring `penalty_path` for every
caller. Finding 2 is closed by solving each call a second time with the old solver inside the
candidate arm. I checked that this second solve can be built and reproduces main's solver bit for
bit (finding 3 says what it requires). Three gaps remain. Each could let the replay pass, or judge
the wrong thing, when something has changed:

- The plan compares candidate rows against K2c margin-pass rows. Those rows lack the columns and
  record fields that item 5 compares, and they come from a different run (finding 1).
- The threshold-indicator rule does not fit the indicators the study rows actually hold. Its flips
  are missing from the list of outputs that trigger regeneration (finding 2).
- The plan leaves unstated how the in-call reference keeps the study unchanged when the reference
  raises an error or warns (finding 3).

Each fix is a text change plus harness work, and none reopens the mode or the algorithm.

## How the checks were made

- I read the harness, the judge and the committed records. Counts come from short `zcat | python`
  passes over `run/margins.jsonl.gz`, `run-three-class/margins.jsonl.gz` and
  `run/replay.jsonl.gz`.
- **Loading the reference under a private module name.** I ran `spec_from_file_location` on
  `/tmp/claude-0/wtsv_4fca3008/src/cleverly/learners/_l1_logistic.py` as
  `cleverly.learners._l1_reference`, in the project venv with threads at 1. The candidate
  package was the main checkout's modified working tree.
  - Without `sys.modules[name] = module` before `exec_module`, the import fails in `dataclasses`
    (`sys.modules.get(cls.__module__).__dict__` on `None`, at the `L1Work` dataclass).
  - With it registered, the relative imports `.._typing`, `.._warnings` and `..exceptions` resolve
    to the candidate package.
  - `penalty_path` on a binary and a three-class fixture (n = 1,500, p = 8, default grids) gives
    SHA-256 `40c74fab…` over every intercept and coefficient. The baseline worktree imported
    normally, with `PYTHONPATH`, gives the same hash.
  - `ref.L1ConvergenceError is cand.L1ConvergenceError` is `False`.
- **Not a plan finding.** The cleverly-tmle main checkout (branch `claude/project-thread-dowgzn`
  at `4fca3008`) already has uncommitted K2d solver code: `_newton`, `_quadratic` and
  `_line_search` in `src/cleverly/learners/_l1_logistic.py`, plus an untracked
  `tests/unit/_l1_reference.py`. Item 4 already requires tolerances on the reviewed head, which
  covers this. I name it only so nobody takes a measurement on this tree for one on the reviewed
  head.

## Status of the review-1 fixes in scope

| review 1 | rev 2 fix | status |
| --- | --- | --- |
| 1 `L1Logistic` cells unreplayed | all-callers wrapper; all 2,400 learner keys replayed with fresh baseline | **Closed in design.** `L1Logistic.fit` calls the module-global `penalty_path` (`_l1_logistic.py:954`). The learner fits run in the study's `estimator()` (`canonical_ctmle_sequences.py:790-794`, `_option_patience_laws.py:388`), inside the key's `fit_one`, so the per-key `_STATE` captures them. The learner cells are separate cells (`pilot/project.json`), and neither feeds a SuperLearner that would swallow a refusal (`super_learner.py:516`). One control is still missing (finding 3). |
| 2 two worktrees lose the active-set check | in-call reference, `_measure` unchanged | **Closed in principle.** It can be built, and it is bitwise (checks above), but only under conditions the plan does not state (finding 3). |
| 3 tolerance cap, strata, overlap, timing, exceedance | items 4 and 6 | **Mostly closed.** The cap is restated correctly, the strata follow the K2c factors, the overlap rule is the right one and the timing is right. Remaining: an undefined δ, an explanation band looser than the cap, an ambiguous draw, and no rule for solver changes after the replay (findings 4 to 6). Cross-run noise in the pilot's estimate changes is finding 1. |
| 7 regeneration too broad | item 6 | **Closed for record decisions.** Indicator columns are missing from the list, and the narrowing of 2.4 needs to be stated as an interpretation (findings 2, 8). |
| 12 harness details | items 3, 5 | **Partly closed.** Row-count and label mismatches as REVISE, and K2c's 30 pilot keys, are closed. The threshold indicators are not (findings 1, 2). |
| 14 glmstar transitivity | item 7 | **Not closed.** The glmstar arm itself changes under K2d (finding 7). |

## Findings

### 1. Major. The K2c margin-pass rows cannot serve as the baseline for what item 5 compares

Item 3 takes the baseline rows for the C-TMLE path keys from K2c's margin pass
(K2d-plan.md:67-75). Item 5 compares each candidate key "with its baseline rows" (:114-115). The
fresh baseline worktree run covers only the 2,400 learner keys and K2c's 30 pilot keys (:76-79).
The margin-pass files cannot support that comparison:

- **The constructed path is absent.** In `run/margins.jsonl.gz`, all 8,370 `CTMLESelection`
  records hold `cv_risk, final, psi, selected, stopped_at, strategy, train_risk, type, variance`.
  None holds `n_steps`, `path` or `labels`. The judge says so itself: "absent from the margin-pass
  records" (`judge.py:56-62`). Item 5's "the `path` union" and item 6's regeneration trigger
  therefore have no baseline on about 6,400 lasso and patience keys. Run as written,
  `_decisions` (`judge.py:48-53`) compares `()` against the candidate's full tuples and flags
  every such key. If the harness drops the field instead, the comparison never happens. Only the
  1,200 three-class lasso records in `run-three-class/` carry the path.
- **The rows were stripped.** `_fit_task` keeps only `estimate`, `std_error`, `estimand`,
  `scenario`, `cell` and `property` (`replay.py:290-298`). The margin-pass rows have exactly those
  keys (43,743 `cell/estimate/property/std_error`, 3,197 `estimand/estimate/scenario/std_error`).
  The study rows themselves carry `truth`, `covered`, `rejected`, `ci_lower`/`ci_upper`,
  `tmle_estimate`/`tmle_std_error`/`tmle_covered` and `package_selected`/`package_final`/`package_accepted`.
  The sources are `tests/studies/evidence/properties.py:519-532`,
  `canonical_ctmle_sequences.py:981-1012` and `ctmle_derivative_properties.py:410-414`. Item 5's
  threshold-indicator comparison has no baseline column to read.
- **It is a different run.** The margin pass ran at `69d4eff` in K2c's container. Its environment
  record lists Python, NumPy, SciPy, glmstar and `nproc`, with no CPU model or BLAS build
  (`run/margins-environment.json`). The candidate arm runs at the K2d head, possibly in a runner
  thread on another machine of the same class. BLAS kernels are chosen per CPU, so the row and
  `cv_risk` differences, and the pilot's estimate changes that set the tolerances, mix the solver
  change with machine differences. Stage 1's check runs "both commits in one venv" (:73-75). It
  shows the two commits agree, not that today's environment reproduces the stored file.
- **Plan 2.4 item 2** asks for keys "refit at baseline and at candidate", with both arms' rows in
  the evidence directory. K2c met this by running both arms in its replay (`replay.py:467`).

Fix: run the baseline worktree arm fresh, with the K2d harness, on every replay key and every pilot
key. Run it in the same runner and environment as the candidate arm, with full rows (every column)
and full records. Use the K2c margin pass only to choose near-tie keys. The cost is about 15 more
CPU-hours (34 CPU-hours for 38,570 margin keys is about 3.2 s per key, times about 17,000 keys).
Add the CPU model and `threadpoolctl.threadpool_info()` to every environment record. If the plan
keeps the reuse, it must refit one key per path-reading cell at `4fca3008` in the replay's
environment, bitwise against the stored rows, and it still needs fresh baselines for the path and
indicator comparisons. That is most of the cost anyway.

### 2. Major. The threshold-indicator rule does not fit the indicators the rows hold, and its flips trigger no regeneration

Item 5 compares, "for each row with a truth or a critical value", the coverage or rejection
indicator, with "its margin the baseline distance to the threshold in estimate units"
(K2d-plan.md:119-123). Item 6 calls such a flip REVISE only above the estimate tolerance (:146-147).
The regeneration trigger lists `selected`, `final`, `stopped_at`, the `path` union, the derivative
pair, a refusal, or a row outside tolerance (:141-145). Checking against the rows:

- The rows already carry the indicators as columns. `covered = int(low <= truth <= high)` and
  `rejected = int(reported_pvalue(estimate) < alpha)` come from `properties.py:530-531`, and
  `covered` from `canonical_ctmle_sequences.py:1012`. Recomputing them in the judge would
  duplicate the study's own rule. Stage 1's promise to list "the studies whose rows carry these"
  already has its answer: every row in all seven modules does.
- `rejected` is a p-value threshold, so "estimate units" has no direct meaning for it.
- `option_patience_properties.py:245-257` defines three readings: `stopped` (patience path shorter
  than the whole path), `excludes` (confounder outside the selected set) and `paired` (`covered =
  int(difference == 0.0)`). The first two are decisions, not thresholds. The third is an exact
  equality, so its baseline margin is 0 whenever `covered = 1`. Under item 6, any flip of it is a
  near tie, never REVISE. The `reported_displacement` cells include `lc2_lasso` and `lc2_learners`
  (`canonical_option_patience.py:102-108`), so this applies to path-reading keys.
- An indicator flip inside the tolerance is a near tie. It changes a committed row column that the
  study's verdict reads, yet it is not on item 6's regeneration list. The committed artifact would
  then disagree with what the K2d head computes.
- Other row columns are not compared at all: `tmle_estimate`, `tmle_std_error`, `package_accepted`
  (the accepted steps), and the control rows' estimates.

Fix:
- Record every row column (finding 1). Compare every integer and string column exactly, and every
  float column within the item 4 tolerance, in its own units.
- Class an indicator flip as follows:
  - If a record decision flips on the same key, it follows that flip's class.
  - An interval indicator's margin is the baseline distance from `truth` to the nearer interval
    bound. A rejection indicator's margin is `(|estimate / SE| − z_crit) · SE`. Either margin is
    compared with `tol_estimate + z_crit · tol_SE`.
  - A flip of a decision-derived or exact-equality reading (`stopped`, `excludes`, `paired`) with
    no record flip is REVISE.
- Add "any row column other than an estimate or SE" to item 6's regeneration trigger.
- Extend selftest control (c) with one planted case for each of the three kinds.

### 3. Major. The in-call reference keeps the study unchanged only under conditions the plan does not state

Item 1 says the study "runs exactly as it would on the K2d head" (K2d-plan.md:48-49). That holds
for returned values (checks above), but not in four cases:

- **Registration.** The private module must be put in `sys.modules` before `exec_module`, or the
  import fails. The plan should say so, and record that `_typing.py`, `_warnings.py` and
  `exceptions.py` are byte-identical between the two heads. The reference imports those from the
  candidate package, so if they differ the reference is not exactly main's.
- **Exceptions.** K2c's wrapper solves the reference ("slow") first and lets its exception
  propagate (`replay.py:166`). Copied as is, a penalty where only the old solver refuses would hand
  the study the old solver's refusal. That refusal is a different `L1ConvergenceError` class (checks
  above). The candidate row would then show a refusal the K2d head never makes, and a refusal
  difference in either direction could vanish from the key's `error`. Correct handling:
  - The candidate's exception propagates unchanged.
  - The reference's exception is caught and recorded on the path entry.
  - A call where exactly one solver raises is a per-call refusal mismatch, judged REVISE.
- **Measurement errors.** `_measure` runs outside any `try` (`replay.py:176`). An exception there
  would fail the study's key. It should be recorded as an unmeasured call (REVISE), never raised.
- **Warnings.** Run the reference under `warnings.catch_warnings()`, so it adds nothing to what the
  study sees. No in-scope study traps warnings today (grep of the seven modules and
  `band_rerun`/`asymmetric_refit`). The old built-in path raises through `_warn` only in the
  glmstar fallback.

There is also no control that the wrapper reaches the calls finding 1 is about. K2c's measurement
was gated by `in_ctmle` (`replay.py:160`). A copied harness that keeps the gate would let
`project`'s `paths` column, and the learner keys, show no calls, and nothing would fail.

Fix: state the four requirements in item 1. Add selftest controls:
- (e) a reference-only refusal and a candidate-only refusal, each judged REVISE, with the study
  seeing only the candidate's outcome;
- (f) a harness-level mutation: patch the candidate's `_solve` to zero its smallest nonzero
  coefficient, run one `binary_learners` key and one derivative key with `lambdas=None`, and
  assert `flips > 0` on an `L1Logistic` call and on a `cv_penalty` fold call.

### 4. Minor. The exceedance rule names an undefined δ, and its band is looser than the cap and than plan 2.4's tolerance

Item 6 explains an exceedance with no flip when "(a) every in-call path change … is within the
declared probability and gradient δ, and (b) the estimate change is at most `1e-6` of that row's
baseline SE and the SE change at most `1e-6` relative" (K2d-plan.md:148-153).

- **No probability δ is declared.** K2c's tolerances declare `delta_active` (gradient) and
  `delta_risk`. Probability is measured but not declared (`pilot/tolerances.json`;
  `judge.py:162-173`). Item 4 does not add one.
- **The cap binds the pilot but not the replay.** The cap holds the declared estimate tolerance to
  `1.12e-9` and the SE tolerance to `2.98e-11` (:104-108). Condition (b) then accepts about
  `3e-8` in an estimate at a typical SE of 0.03, and about `3e-8` in that SE. The first is about 30
  times the estimate cap, the second about 1,000 times the SE cap. Condition (a) holds almost by
  construction, since δ is ten times the largest measured change. So `1e-6·SE` is the replay's
  real tolerance, and a pilot that would set a tolerance at a tenth of it is REVISE before the
  replay.
- **Plan 2.4 item 3** requires "the declared float tolerance on estimates and SEs". If the replay
  holds, the study is not regenerated; otherwise a moved result regenerates. An explained key is
  outside the declared tolerance and still regenerates nothing.
- Property rows with a missing or NaN SE have no `1e-6·SE` bound.

Fix:
- Declare `delta_probability = 10 ×` the largest probability change, with the floor, and cap it.
- Declare the explanation band as the second tier of the 2.4 tolerance, with its reason. One
  candidate reason: `1e-6·SE` sits far below the precision the studies report. Then the cap and
  the band are one consistent contract. Otherwise explained keys regenerate their study.
- An explained key must also have no indicator flip (finding 2).
- A row with no finite SE is held to the item 4 estimate tolerance alone.

### 5. Minor. The stratified pilot draw is not fully defined

Item 4's strata (K2d-plan.md:91-103):

- **Overlap.** One key can belong to several strata. A three-class treatment-correct derivative
  key at a small penalty is in three. The draw order and de-duplication are unstated, so "about
  110" and the seed `20261120` do not fix the key set.
- **"The chosen pair's smaller penalty"** is ambiguous when a record holds one pair per training
  set (cross-fitted cells, `ctmle.py:3580-3640`).
- **The polished stratum.** The margin pass ran the built-in arm only. Polish counts exist only in
  the glmstar arm's path entries of K2c's pilot and replay (`replay.py:177`). So this stratum can
  draw only from K2c's replay keys, all of which K2d replays anyway.
- **Order.** The learner strata need baseline rows before `judge tolerances` runs, but Order step 4
  lists the pilot before the learner-cell baseline runs (:391-392).

Fix: draw strata in the listed order, without replacement across strata. Take the smaller penalty
as the minimum over every training set's pair. Define "polished" as `polished > 0` on K2c's glmstar
arm in `pilot.jsonl` or `replay.jsonl`. Run both arms on every pilot key inside the pilot itself,
as K2c's pilot did (`replay.py:432`), which finding 1 also asks for.

### 6. Minor. "Solver code changes" is undefined, and nothing covers a change after the replay

Item 4 remeasures tolerances "if solver code changes after they are set and before the replay"
(K2d-plan.md:85-86). The plan does not say which files count. It has no rule for a change that
acceptance review asks for after the replay, before the PR merges.

Fix: record the blob hashes of `_l1_logistic.py`, `_glmstar.py` and `estimators/ctmle.py` in
`tolerances.json` and in the replay environment. Have the judge refuse a replay whose candidate
blobs differ from the tolerances' blobs. Require the PR head's blobs to equal the replay's. Any
later change reruns the pilot and the replay, or a subset declared before the rerun, ahead of
merge.

### 7. Minor. The glmstar transitivity argument compares against a glmstar arm that K2d itself changes

Item 7 reasons that decision equality is transitive on keys with no K2d flip, and that the numeric
bounds add (K2d-plan.md:154-163). But the glmstar arm re-solves every start whose residual is above
tolerance with the built-in `_solve` (`_l1_logistic.py:761` at `4fca3008`). It also re-solves a
whole failed path with the built-in `penalty_path` (`:809`). K2d replaces both. So
`l1_solver="glmstar"` at the K2d head is not the arm K2c measured, and the chain glmstar(old
polish) ≈ old ≈ new says nothing about glmstar(new polish) on polished penalties. Those penalties
matter: K2c found polished keys had two to five times the REVISE rate, and the three-class witness
polished 28 of 99 penalties (`K2c-acceptance.md`, "Two contributing factors", "Three-class
keys"). Rerunning glmstar only on K2d-flipped keys does not cover this.

Fix: on the K2d head, run K2c's glmstar mode (in-call, glmstar against the new built-in) on every
K2c replay key whose glmstar arm recorded `polished > 0` or a fallback. Restate the reference's
figures from that run. Otherwise, reword the reference to say its figures were measured against
the `4fca3008` solvers and are not re-established for the K2d head; G3 measures speed only.

### 8. Minor. Item 6 narrows plan 2.4 and should say so; stage 1's equivalence sample is per study, not per cell

- Item 5 lists "every fold path's active set through `flips`" among the outputs that must match
  (K2d-plan.md:117-118). Item 6 lets such a flip inside δ pass with no regeneration when the
  recorded outputs are equal (:141-145). Plan 2.4 regenerates when "a discrete decision moves".
  Review 1's finding 7 asked for this narrowing, and it is a reasonable reading: regenerating
  would reproduce the committed artifact within tolerance. But it is still an interpretation of
  the parent plan, and plan 2.2 allows loosening a default only with the reason stated before the
  runs.
- Stage 1 checks the `69d4eff`→`4fca3008` equivalence on "five keys per study" (:73-75). The
  diff touched `inference/*.py` and `ctmle.py`. Cell-specific code paths (clustered, multi-arm,
  cross-fitted) can escape a random five.

Fix: state the interpretation in item 6 and the packet, with that reason, for the X106 lead to
accept. Move "fold active set" from "must match" to "must match or be a reported near tie". If
finding 1's reuse stays, check one key per path-reading cell.

### 9. Nit. "The patience gap" is listed as a margin, yet patience-stop flips have no margin

Item 3 lists "the patience gap" among K2c's margin definitions, then says flips "in … the patience
stop … have no measured margin and are REVISE" (K2d-plan.md:80-83). The second matches
`judge.py:65-72`. Drop the first.

### 10. Nit. `_measure` uses the candidate's `_normalized`

`_measure` normalizes the weights with the candidate module's `_normalized` (`replay.py:105,
112`). The plan's list of helpers kept byte-identical (K2d-plan.md:229-231) does not include it.
Add `_normalized` to that list, or have `_measure` use the reference module's copy.

### 11. Nit. Record the reference blob against `git show`

Item 1 records the reference's blob hash (K2d-plan.md:43-44). Also assert that it equals
`git show 4fca3008:src/cleverly/learners/_l1_logistic.py | git hash-object --stdin`, as the
sentinel for the reference, and refuse on mismatch.

## What holds

- Mode E under M1 (b), with the old solver as the in-call reference. The flip margins come from the
  reference (`_measure(fast=new, slow=reference)`), so they are baseline margins as K2c defined them.
- Every C-TMLE decision fed by the path has a record and a margin:
  - lasso and patience selection: `cv_risk`, `selected`, `stopped_at`;
  - the derivative pair through `cv_penalty`: `CTMLEDerivativeFit.cv_risk` is the per-training-set
    `cv_penalty` risk (`ctmle.py:3611-3623`), and the partner is a function of the index.
- No in-scope code catches `L1ConvergenceError`. A refusal reaches the key's `error`, so the
  judge's `same_refusal` rule sees it, once finding 3's per-call rule covers reference-only
  refusals.
- The cap on the declared tolerance is restated correctly as K2c's contract, and the overlap rule
  matches K2c's treatment of flipped pilot keys. Measuring on the reviewed head is the K2c review-3
  rule.
- Replaying every learner key on both arms and replaying K2c's 30 pilot keys close the coverage
  holes of review 1's findings 1 and 12.

## Model level

No step needs Opus high. Findings 1 to 3 are specification and harness work that rev 3 can settle.
I suggest a short confirmation that rev 3 adopts findings 1 to 3. A full third review is not
needed.
