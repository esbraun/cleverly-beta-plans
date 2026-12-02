# X94 plan review 5 (rev 3.0: Path B, reduced S-c, section 3.7)

**Verdict: revise and re-review.** The re-review can be narrow: section 5.3, the branch
statements of sections 5.1, 5.2 and 8, and the joint-learner validator of section 3.5. PR A and
A′ (and B, once its branch is pushed) can proceed in the meantime. No study gates them, and
neither blocker touches their code.

Plan read: `rows/X94/plan.md` rev 3.0 at plans `claude/project-thread-uaoq5d` @ 1e6599bb.
Reviews read: `plan-review.md` to `plan-review-4.md` and their remediation tables, and
`progress.md`. Policy read: plans PR #1084, which is merged. On `origin/main` that means
`guide/x129-assessment.md` and the 2026-11-29 line of `guide/decisions.md`. Also read
`guide/studies.md` and `guide/process.md` on `origin/main`.

Code read:

- cleverly-tmle base 305c37ce3 (`/home/user/cleverly-tmle`). In `longitudinal/sequential.py` I
  read `SequentialStep` (:700-800), `constant_nodes` and `boundary_cells` (:4540-4610),
  `_pooled_targeting` (:5837-5975) and `pooled_node_inputs` (:6060-6105). I also read
  `validation/longitudinal.py:900` and `:1494`.
- PR A at `/home/user/x94` (`claude/project-thread-uaoq5d`; local HEAD is cab70c7e1 and origin is
  0e49aed29). I read `_support.py:715-725` and `:1760-1830`, `learners/torch/_core.py:360-440`,
  `docs/technical-reference/nuisance-learners.md:160-245`, `tests/canonical/replay_committed.py`,
  and `CLAUDE.md`.
- PR B at `/home/user/x94-b` (`x94-part-b` @ 70ab4d766): `learners/torch/hazard.py:221-241`.
- `docs/architecture-invariants.md` on cleverly-tmle `origin/main` (bee56c35e), "Option defaults
  keep the shipped code path".

I checked the S-c law with a 10^6 to 2·10^6-unit simulation, written from section 5.3. It
reproduced the truths (always 0.2259, never 0.2996), the follower shares (28% and 31%), the
maximum weights (13.7 and 27.3), zero mass below 0.01 (the smallest cumulative probabilities are
0.073 and 0.037), and an effective sample size per unit of 0.21 and 0.24. The law and its
positivity budget are as stated.

Severity scale as in reviews 1 to 4: **B** blocker, **M** major (fix in the plan before the PR
that owns it is written), **m** minor (fix in the owning PR), **N** nit.

Counts: 2 blockers, 2 majors, 12 minors, 8 nits.

## Summary against the five questions

1. **Path B consistency.** No certificate language is left, no study gates A, A′, B or B′, and no
   row names a learner. The `excluded_learners` removal is complete in the plan. One docs line it
   misses is m11. The qualifier decision is consistent with B2, and its reasons hold. The
   hand-over is stated only as an obligation on a plan that does not exist yet (m10). The S-c key
   value `td_transformer` is kind 3 in substance. But the plan does not say what a joint learner
   that is not a `TDTransformer` reads, and such an object would bypass the causality probe (M2).
2. **Reduced S-c.** The law, positivity, truths, sizing arithmetic, cost and memoized reuse are
   sound. Arm K does make the remainder zero, but not for the reason the plan gives for the
   controls. Both mutation controls are built on `regression_target`, which the pooled targeting
   does not read. Under K, double robustness hides any Q-side seam error anyway. The design test
   would find both limit biases near zero, so the study cannot be declared as planned (B1). K's
   stated role is overstated, and the head-to-factor seam has no study-level witness (M1).
   Dropping S and G loses nothing. Dropping O removes the cheap reference that separates "this law
   is hard for the shipped targeting" from a seam defect (m12). Under the assessment, the T = 5
   row is kind 3, but its coverage on the other axes is unstated (m7).
3. **Section 3.7 and staging.** Every review-4 finding was adopted as its remediation table says,
   and I checked each one in the text. The staging of section 8 is coherent: B after A, B′ after
   A′ and B, C after A′ and B. Four follow-ons: the A′ replay does not exercise the torch-imported
   branch (m5); B′ may land after S-c is registered (m6); the probe's mask flips can produce
   `NaN` (m4); and the public `TDTransformerModule` needs torch at class definition (m3).
4. **S-a and S-b artifacts.** cab70c7e1 is on `origin/claude/x94-sa-run`, but the plan's "kept"
   has no mechanism once `close-row` deletes `progress.md` (m2). Nothing on `x94-part-b` has
   ever been pushed: 27 commits, including f9288dbae, 150500821 and all of part B's reviewed code.
   The plan says "the branch keeps commits f9288dbae and 150500821", which becomes false at the
   rebase that section 8 prescribes (B2).
5. **Missing, wrong or over-scoped.** Section 3.4 states the wrong `HazardNetwork` defaults (m1).
   X80 has landed, so `HazardNetwork` with `ratio_trim=` needs a composition row (m8). The S-c
   sizing does not name the guide's fallback for small pilots (m9). Nothing in section 3.7 is
   over-scoped beyond what review 4 settled.

## Findings

### B1. The S-c mutation controls cannot fail: `regression_target` does not reach the estimate, and under K no Q-side seam error can

Location: 5.3 "X (mutation control)" and "Rows and gates"; 2.2, last paragraph.

**What the code does.** `_pooled_targeting` (`sequential.py:5837-5975` at 305c37ce3) builds each
node's fluctuation outcome with `pooled_node_inputs`. That calls
`_pseudo_outcome(data, carried, time, cause)` (`:6104`), where `carried` is the pooled
**targeted** prediction of node `t + 1` (`:5967`). The docstring says the same (`:5853-5856`).
`stitched.regression_target[time]` is only stored on the step (`_targeted_step(...,
regression_target=...)`, `:5961`). Three things read it later:

- `constant_nodes` and `boundary_cells` (`:4564`, `:4599`), which act only when the target is
  constant (0/1) on `trained_on`;
- the nuisance-loss diagnostic (`validation/longitudinal.py:900`);
- the boundary listing (`validation/longitudinal.py:1494`).

The `SequentialStep` docstring (`:784-790`) states it outright: "A nuisance-loss diagnostic
compares `initial` against this array."

So the two mutations behave as follows:

- **X1** composes `regression_target` from the observed pass. At an interior node this changes a
  continuous array that no estimate or SE reads. The plan's limit bias, "the score it leaves
  unsolved, `E[H_t (Z_t − Z̃_t)]`", does not exist: the score is solved with the correct
  carried pseudo-outcome whatever `regression_target` holds.
- **X2** composes it from node `t + 2`. That has the same null effect at interior nodes, and is
  undefined at `t = k − 1`.

The design test as specified would compute limit biases of about 0 for both and fail its own
check ("fails if neither mutation reaches 2.5 SD"). That catches the problem, but it means the
study as planned cannot be declared. "X2 is expected to reach it on all three" is wrong.

**The deeper problem: K is blind to the Q side by construction.** In K the treatment and
censoring factors are declared at their true values, so the remainder of section 2.2 is
identically zero *whatever* the initial `Q̂` is. That is the point of K, and it means any seam
error confined to the outcome side cannot bias K. That includes the realistic ones: stitching
the observed-pass head (the section 4 unit mutation), reading another regimen's or horizon's
head, or shifting the node index of `initial`. Such an error costs efficiency, and the influence
curve evaluated at the fitted `Q̂` still estimates that larger variance, so K stays calibrated.
The only seam outputs that K reads in a non-doubly-robust way are the constant-fold and boundary
inputs, and those are rare at 6% events per node. No mutation of the outcome side can make a K
control fail, whichever field it touches. This is CLAUDE.md's "exact-law checks are blind to
terms that vanish at the truth", applied to the control.

**Fix.** Put the control on an arm where the estimate leans on the seam's `Q̂`. My
recommendation:

- **Arm M (reporting).** K's fit with the censoring factor declared true and the treatment factor
  declared from a deliberately wrong model: the true `g` with its `f(W)` terms removed. The law
  puts `f(W)` in both `g` and `Q`, so the residuals align (section 2.2). The design test checks
  M's positivity budget. M's own calibration is not gated, because its bias depends on the
  network's rate.
- **X1′ and X2′.** M with a Q-side seam mutation that reaches the targeting offset. X1′ stitches
  the observed-pass `Q̂_t` as `initial[t]`, which is the realistic bug. X2′ stitches node
  `t + 1`'s regimen-pass head as node `t`'s initial, an off-by-one in the read positions.
- **Gate X on the paired shift X − M.** This is a power cell: the shift's mean over the declared
  R exceeds a declared multiple of its Monte Carlo SE. The design test computes its limit at
  n = 50,000 with the section 4 stub, mutated and unmutated under the same wrong `g`, and its
  power from the pilot's paired SD (guide "Power cells"). Gate X's coverage below 0.85 as well,
  only on the targets where the stub predicts at least 2.5 SD of bias. The paired shift does not
  depend on the network's own error. The coverage gate does, which is why it is the second gate
  and not the first.
- Keep X1 and X2 (the `regression_target` mutations) as **unit** mutation controls of the
  boundary reading only, at the horizon node, where the target is 0/1 and `constant_nodes`
  reads it.
- Rewrite 2.2's last paragraph and the "Rows and gates" bullet to match.

M re-targets J's networks, so the cost rises only by M's and X′'s targetings, a few seconds per
replicate.

### B2. Part B's branch, and the S-b commits the docs will cite, exist only in this container

Location: 5.2 ("The branch keeps commits f9288dbae and 150500821"); 8 step 3 ("`x94-part-b`
rebased onto main"); `progress.md` "PR B ... local branch".

`git branch -r --contains` finds no remote branch holding f9288dbae, 150500821, 8fd9dcf2b,
d7e7e0fcb or 70ab4d766. `x94-part-b` has no upstream, so all 27 commits since 305c37ce3 that are
not part A's are local. That includes part B's code, reviewed three times (`impl-review-b.md`),
and the S-b re-pilot and diagnosis that the documented limits will cite. A reclaimed container
loses all of it (`guide/process.md`, "Commit and push before going idle"; "Name what you push").

Two things make the plan's sentence false even before any loss:

- the rebase that section 8 prescribes rewrites f9288dbae and 150500821 to new ids, so the
  rebased branch no longer holds them;
- PR B is squash-merged, and both repos delete a branch when its PR merges.

Fix. State this in 5.2 and 8, and do the first step now:

1. Push `x94-part-b` as it stands today (70ab4d766) to a cleverly-tmle branch that is never
   rebased, for example `claude/x94-sb-pilot`, and name it in `progress.md`.
2. Add it to plans `tools/branch-keep.txt` (see m2), with the reason "X94 HazardNetwork limits
   cite f9288dbae and 150500821".
3. Do PR B's rebase on a separate branch: `x94-part-b`, pushed, or the row branch after PR A
   merges.
4. Cite the commits in the docs and in 5.2 as "`claude/x94-sb-pilot` f9288dbae (re-pilot),
   150500821 (diagnosis)".
5. Push the untracked PR-body draft `.pr-b-body-waivers.txt` with the rebased branch, or move it
   to the plans row.

### M1. K's role is overstated, and the seam that maps heads to the mechanism has no study-level witness

Location: 5.3 "K ... A bias or an SE miss in K is then the seam's, the targeting's or the
variance's ... K is the arm that isolates the estimator code"; section 4, the seam bullet.

As B1 explains, K tests the shipped pooled targeting and variance with the joint path's offsets,
and almost nothing the seam owns. In K the heads are not read, the initial cannot bias, and
`regression_target` only feeds the boundary reading. Only J reads the treatment and censoring
heads, through `joint_fold_fits` → `fit_mechanism`. The censoring convention flip (`1 − ĉ_t`,
App I against `data.py:15`) and the read positions of the heads are therefore exercised in the
study only by J. In J, double robustness again damps a mechanism-only error when `Q̂` is good.

Fix:

- Reword K: "K checks that the pooled targeting and the variance are calibrated when the
  initials come from the joint path and the mechanism is exact. It cannot see an outcome-side
  seam error (B1), and the heads are not read."
- Make the section 4 seam stub return the heads in the heads' own convention (`P(C_t = 0)` for
  censoring, `P(A_t = 1 ∣ H_t)` for treatment), so that the stub test exercises the flip and the
  positions. Add a deliberate mutation: dropping the `1 − ĉ` flip breaks the `rtol=1e-12`
  reproduction.
- State that the study's seam evidence is the stub reproduction, the unit mutations, J's
  calibration and X′ (B1).

### M2. `joint_learner=` accepts any object with the protocol; such an object bypasses the causality probe, and its key value is undefined

Location: 3.5 (`joint_learner: object | None`, `_validate_joint_learner`); 3.5 "Support key";
3.7.6 "Joint (C)"; 3.7.8 "The causality probe"; 4 ("`LTMLE(joint_learner=stub)`").

The section 4 seam test passes a stub through `LTMLE(joint_learner=...)`, so the validator must
accept something other than `TDTransformer`. The plan says neither what it accepts nor what key
value such an object reads. The causality probe lives in `TDTransformer`'s fit (3.7.8). A
third-party object with `fit_panel` and `predict_panel`, or a `TDTransformer` subclass that
overrides `fit_panel`, would read the S-c row (`("joint_learner", "td_transformer")`) with no
probe. Section 3.7.6 rests the row's coverage of hooked fits on that probe ("instead of trusting
it"). Under Path B the row may cover any network *inside* the joint path, but only if the
property the theory needs is enforced. Here it would not be.

Fix (recommended):

- `_validate_joint_learner` accepts only `TDTransformer` instances whose `fit_panel` is the
  package's own (`type(x).fit_panel is TDTransformer.fit_panel`). It refuses anything else with
  a `TypeError` that says the joint path needs the package's training and probe and that a custom
  network goes in through `module=`.
- The seam stub reaches the estimator by monkeypatching `joint_fold_fits` in the test, not
  through the public option.
- Rename the option value to name the path rather than the class, for example
  `("joint_learner", "deep_ltmle")`, or state that `td_transformer` names the path. Then the key
  plainly reads the construction (kind 3), not a learner class.

### m1. Section 3.4 states the wrong `HazardNetwork` defaults

Location: 3.4 first bullet, `HazardNetwork(hidden=(64, 64), …same training arguments…)`; 9 Q3.

`x94-part-b` @ 70ab4d766 (`learners/torch/hazard.py:221-233`, d7e7e0fcb "a four-layer SiLU hazard
network by default") has `hidden=(64, 64, 64, 64)`, `activation="silu"`, `lr=1e-3` and
`patience=20`. Its training arguments are not the MLP's `3e-3` and `40`. The S-b re-pilot and the
limits sentence of 5.2 describe these defaults.

Fix: write the actual signature in 3.4. The 3.7.7 size estimate of about 100 KB per fold network
holds for four layers.

### m2. "`claude/x94-sa-run` is kept" has no mechanism after the row closes

Location: 5.1 "Nothing is lost"; 7 (the limits cite cab70c7e1).

cab70c7e1 is on `origin/claude/x94-sa-run`, so it is reachable today. But `close-row` deletes
`rows/X94/`, which is the only file that protects the branch, and the weekly `branch-hygiene` job
then deletes it (`guide/process.md`, "Branches"). The archive ref
`refs/archive/branches/<branch>/<date>` survives, but clones do not fetch it. Shipped docs that
cite the commit need a ref that resolves.

Fix: add `claude/x94-sa-run` (and B2's `claude/x94-sb-pilot`) to plans `tools/branch-keep.txt`,
with the reason, in the PR A plans update. Alternatively, tag both commits in cleverly-tmle. Say
in 5.1 which mechanism is used.

### m3. `TDTransformerModule` is a public `nn.Module` subclass, which cannot be defined without importing torch

Location: 3.7.8 "A public default module"; 3.1 ("the torch modules import torch only inside
functions, so `typecheck` and `docs` run without it"); 3.7.11 (`docs/api/learners.md`).

A class that subclasses `torch.nn.Module` imports torch when it is defined. Exporting it from
`cleverly.learners.torch`, whose import must work without torch, needs a lazy route, for example
a module-level `__getattr__` that imports a `_transformer_module.py`. The API page then cannot
autodoc it in the `docs` job, which runs without torch and with `-W`. The same applies to any
user-facing `nn.Module` the docs show.

Fix: say in 3.7.8 how it is defined and exported (the lazy `__getattr__`, pickled by reference
to the private module). Say in 3.7.11 how `docs/api/learners.md` documents it without torch: a
hand-written entry, or `autodoc_mock_imports = ["torch"]` for that page if the docs config
allows it.

### m4. The probe's random mask flips can fully mask a query row, and the resulting `NaN` reaches position `s`

Location: 3.7.8 "Every later field perturbed"; 3.7.10 control "`TDTransformerModule` passes with
the masks perturbed".

Flipping every `attention` entry whose query or key is after `s` can leave a later query row with
no visible key. The softmax of that row is `NaN`, and in the next layer the masked weight `0`
times a `NaN` value is `NaN`. Masked keys still enter the value product. So the default module's
output at `s` can become `NaN`, and the control fails spuriously. The relative-tolerance scale
can also become `NaN`.

Fix: keep the diagonal entry of every query row visible when flipping, so each token sees
itself, and compare only the outputs at `s` with a `NaN`-aware check that refuses on any
non-finite value.

### m5. The A′ A/B replay never runs the new `_validate_learner` walk

Location: 3.7.9 "How it is proved", item 1.

The new walk "runs only when torch is imported" (`sys.modules.get("torch")`). No registered study
imports torch, so a replay process exercises only the torch-absent branch. The invariant's command
also carries `--replicates 20 --jobs 4`, which the plan omits.

Fix:

- Run the invariant's exact command (`replay --all --replicates 20 --jobs 4 --write A|B`,
  `compare --rtol 0`, under the three thread variables).
- Run a second pair with torch imported first, for example
  `python -c "import torch, runpy; runpy.run_module('tests.canonical.replay_committed',
  run_name='__main__')" replay ...`, or an env hook. The walk then runs on every fit.

### m6. B′ may land after S-c is registered; its neutrality proof must then replay S-c

Location: 3.7.9 ("B′ changes no shared module outside the torch package and the hazard branch,
and runs the replay over the registered hazard-path studies"); 8 steps 4 and 5 (C does not wait
for B′).

S-c fits through `_core.py`, `TDTransformer` and the torch package. If C and its S-c record merge
before B′, then any B′ edit to `_core.py`, which the hazard hooks share, touches a registered
study's code path.

Fix: B′'s proof includes `replay --studies deep-ltmle-crossfit` A/B at `rtol 0` whenever S-c is
registered at B′'s base, or B′ is barred from touching `_core.py`.

### m7. The S-c row's coverage on the other axes is unstated

Location: 5.3 "Registration"; 1 "Supported compositions" (clusters and observation weights;
deterministic rules); 3.5 "Support key".

S-c measures static regimens, one horizon (the end of follow-up), a survival outcome with
censoring, no clusters and unit weights. The plan says the row is keyed on the option and the
T = 5 treatment axis, but not whether a clustered or weighted joint fit, a deterministic dynamic
rule, an end-of-study outcome or a multi-horizon fit reads it. The per-horizon heads and seeds
(2.3), at `k < T`, are not exercised by any study row.

Fix: list the axes the registered row fixes, and say which section 1 "supported" compositions read
experimental for want of a row. Alternatively, add one interior horizon (`k = 3`) to the J and K
rows. It costs no network fit, only R.

### m8. X80 has landed, so `HazardNetwork` with `ratio_trim=` needs a composition row, and the base has moved

Location: 1 "Supported compositions"; 8 last paragraph ("X80 ... touches the hazard preflight").

cleverly-tmle `origin/main` (bee56c35e) is 290 commits past the base 305c37ce3. It includes X80's
hazard ratio trim (d7cb18b4e and others), and `longitudinal/hazard.py` changed by about 375
lines. The trim acts downstream of `InitialHazards`, so it should compose. The plan neither lists
it nor tests it.

Fix: add the row "`HazardNetwork` with `ratio_trim=` | supported | the trim reads
`InitialHazards`; integration test". Update section 8's X80 sentence to say it has merged. Expect
PR B's `file:line` references to move at the rebase.

### m9. S-c sizing must name the guide's fallback for a 400-draw pilot

Location: 5.3 "Size".

`guide/studies.md` "Sizing" says the arm-pooled rule cannot size the family when a pilot of a few
hundred draws leaves the predictive SD near half the band. In that case each arm is sized at
target, with a family product of at least 0.95. The S-b 400-draw pilot ("cannot tell a ratio of
1.05 from 1.10") is that case.

Fix: say that the declaration uses the arm-pooled rule if the pilot's predictive SD allows it and
the at-target rule otherwise, and that the design test computes which rule applies.

### m10. The qualifier hand-over to X129 is an obligation on a plan nobody has been told to write

Location: 3.6 "The hand-over is mechanical ... The X129 plan must list them"; 8 last paragraph.

X129 has an assessment and a review, but no plan (`rows/X129/` on `main`). The X94 thread cannot
edit X129's files (`guide/process.md`, "Edit only your own row's lines").

Fix: when PR A merges, send the X129 thread, or the coordinator, the list: `_network_qualifiers`,
`IN_SAMPLE_NETWORK`, `IN_SAMPLE_NETWORK_REASON`, `is_network_learner`, and the pinned tests in
`tests/unit/test_torch_support_labels.py`, with the rule that the torch learners declare no
Donsker marker. Record that the message was sent in `progress.md`. Add a note that the qualifier
is class-keyed (it reads the learner's module), which is acceptable as an interim gate only
because it can never make a fit supported.

### m11. One `excluded_learners` mention is not in PR A's removal list

Location: 3.6 "No learner certificates".

`docs/technical-reference/nuisance-learners.md:244` ("network support labels" row of "The checks
that exist") says "a row's `excluded_learners` keeps a learner-named row and its generic row from
matching one". The removal list names the field, its docstring, `SupportRow.matches` and the
tests (`tests/unit/test_torch_support_labels.py:187`, `:224`), but not this docs row.

Fix: add it to the list.

### m12. Dropping O removes the cheap reference that tells a hard law from a seam defect

Location: 5.3 "Not run"; the red-cell reading ("paired arms on fresh seeds: K against J, then the
network's L2 error").

K and O are not interchangeable: K runs through the joint seam. If K reads red on this law, which
has an effective sample size of about 450 and weights up to 27, the plan's diagnosis cannot say
whether the shipped pooled targeting is itself off at this n on this law. A shipped
`LTMLE(n_folds=5)` with the same declared mechanisms and a main-terms outcome learner costs a few
seconds per replicate and needs no network.

Fix: keep it as a reporting arm K0 on the same draws (calibration rows, not gated), and name it
first in the red-cell diagnosis. Dropping S and G loses nothing the claim needs: they compared
learners.

### m13. Rev 3.0 is not on plans `main`, and its header carries history

Location: plan header; `guide/process.md`, "Revising a plan".

The rule is that each revision lands on plans `main` before its review starts, and that the line
after the title says only `Rev N, date`. Rev 3.0 is at 1e6599bb on the row branch, and `main` is
at 4a0660b8. Its header carries a parenthetical history.

Fix: merge the rev 3.0 plans PR, so the next review pins a main commit, and trim the header.

### N1. `lr_scheduler_interval` "any value beside `train_fn`"

Location: 3.7.1. The default `"epoch"` is a value. Write "a non-default value".

### N2. `optimizer_state_` on the no-validation branch

Location: 3.7.7. With `validation_fraction=0`, `_core.train` keeps the last epoch
(`_core.py:425-428`, `best_state is None`). Say that the snapshot is then taken at the end.

### N3. The memo key

Location: 5.3. Hash every `fit_panel` argument (tokens, masks, regimens, horizons, weights) and
the learner's `get_params()`, not only the tokens and the seed. Keep the memo in memory within a
replicate, so no cache outlives the declared run.

### N4. The S-a limits sentence omits the missing cell's bias

Location: 5.1 "What the docs say". `missing__mlp` has a bias of 0.0020 (95% interval 0.0003 to
0.0036, 0.06 SD) at cab70c7e1 (`properties.csv`). Report it, as the S-b sentence reports its
bias. "The extra spread came from the outcome and treatment fits" comes from the pilot diagnosis,
so say "in the pilot diagnosis".

### N5. The S-c "Limitations" sentence overclaims

Location: 3.7.11 last bullet. "the causality probe enforces the structure the theory needs"
should read "the causal reads the construction needs; the rate condition is the user's, as for
any learner".

### N6. The design test's truth simulation

Location: 5.3 "Truths". A 10^7-unit simulation in the fast suite costs tens of seconds. Commit
the truths with their Monte Carlo SE, and have the fast test recompute them at 10^6 within
tolerance.

### N7. Which commit PR A starts from

Location: 5.1 and 8 step 1. The local row branch is one commit ahead of origin (cab70c7e1, which
is also on `claude/x94-sa-run`). Say whether PR A drops the apparatus from 0e49aed29 or from
cab70c7e1. The squash makes the result the same either way.

### N8. TRACKER and progress

`progress.md` says PR B "moves onto `claude/project-thread-uaoq5d` after PR A merges". Section 8
says it is rebased onto `main`. Make them agree, and add the pushed branch names of B2.

## Checked and sound

- **Path B in every section.** Sections 0, 1, 3.6, 3.7.6, 4, 5, 6, 7 and 9 carry no certificate
  language. A and B ship on tests and documented limits. The red-cell reading registers no
  learner-named row. The limits text matches the assessment's "Support rows" paragraph.
- **The qualifier decision (3.6).** It is the same condition as B2 (kind 1). It only withholds a
  label. Removing it now would open the window it describes. The reason text states theory, not a
  missing study (`_support.py:721-724` is to be reworded as planned).
- **K makes the remainder zero.** Every treatment and censoring factor is declared true and
  untilted, and no cumulative probability falls below the 0.01 bound (smallest values 0.073 and
  0.037). So `R_2` in Thm C.1 vanishes for any `Q̂`, and cross-fitting removes the
  empirical-process term.
- **The X power rule.** At 2.5 SD of bias a 95% Wald interval covers about 0.29, so "coverage
  below 0.85" has power close to 1 at R = 3,200. The threshold is conservative.
- **Cost.** 3,200 × 80 s ≈ 71 CPU-h, 1,200 × 75 s ≈ 25 CPU-h and 400 × 80 s ≈ 9 CPU-h, about
  105 CPU-h. Three cloud shards on 4 cores take about 9 h each plus setup.
- **Memoized reuse.** J, K and X differ only after training (declarations and the post-training
  seam), so sharing the fold networks is valid. The three-draw bitwise check against a fresh K is
  the right guard under section 3.2's claim.
- **Review 4.** All 23 findings were adopted as tabled: M1 to M4, m1 to m10, N1 to N9. The text
  in 3.7.1 to 3.7.12 matches each remediation note.
- **Staging (3.7.9, 3.7.12, 8).** It is coherent, and C needs nothing from B′.

## Remediation table

(For the plan's author to fill: finding, adopted or rejected, section, reason.)

| finding | outcome | plan section | note |
| --- | --- | --- | --- |
| B1 | adopted, one detail corrected | 2.2, 4 (part c), 5.3 | Checked: `_pooled_targeting` builds the fluctuation outcome from the carried targeted prediction (`sequential.py:5964`, `pooled_node_inputs` → `_pseudo_outcome`); `regression_target` is only stored. Arm M and X1′/X2′ on the stitched initial, gated on the paired shift X − M (power cell) then coverage. Correction: `constant_target` reads only a 0/1 target, which on the joint path is the horizon node, and X1/X2 leave that target alone, so they cannot test the boundary reading. They become unit controls of the nuisance-loss diagnostic at interior nodes, and a new X0 (horizon target from `Q̂_k`) is the boundary-reading control. `validation/longitudinal.py:900` is the SDR transform row, not this path. |
| B2 | adopted | 0 header, 5.0, 5.2, 8 | `claude/x94-sb-pilot` @ 70ab4d766 is the intended keep branch (push pending Eric); bundle named meanwhile. 12 commits are on no remote (27 since the base; 15 are part A's). PR B rebased on the row branch; PR-body draft moves to the plans row. |
| M1 | adopted | 5.3 (K, seam evidence), 4 | The stub returns heads in their own convention and passes through `joint_fold_fits`, with a flip-dropping mutation. |
| M2 | adopted | 3.5, 3.7.6, 3.7.12, 4 | The validator also requires the package's `predict_panel`. The stub reaches the estimator by monkeypatching the per-fold network call inside `joint_fold_fits`, not `joint_fold_fits` itself, so that M1's flip and positions still run. Key value `deep_ltmle`. |
| m1 | adopted | 3.4 | |
| m2 | adopted | 5.0, 5.1 | plans `tools/branch-keep.txt`; tags noted as the alternative. |
| m3 | adopted | 3.1, 3.7.8, 3.7.11 | |
| m4 | adopted | 3.7.8, 3.7.10 | |
| m5 | adopted | 3.7.9 | The torch-imported pair uses a `sitecustomize.py` on `PYTHONPATH`, because an import in the parent does not reach the loky workers of `--jobs 4`. |
| m6 | adopted | 3.7.9 | |
| m7 | adopted (both halves) | 1, 5.3 | The axes are listed, and `k = 3` was added to J and K as gated rows, because the key does not read horizons. Cost: about 110 CPU-h at the planning R. |
| m8 | adopted | 1, 4, 8 | |
| m9 | adopted | 5.3 | |
| m10 | adopted | 3.6 | A hand-over message only. After Eric's 2026-11-30 restatement, PR A ships no network qualifier, so the message says just that. |
| m11 | adopted | 3.6 | The whole "network support labels" docs row goes with the qualifier. |
| m12 | adopted | 5, 5.3 | K0 is a reporting arm and the first step of the diagnosis. |
| m13 | adopted (header) | header | The rev 3.1 plans PR must land on `main` before the re-review. |
| N1 to N7 | adopted | 3.7.1, 3.7.7, 5.3, 5.1, 3.7.11, 5.3, 8 | N7: PR A starts from 0e49aed29. |
| N8 | adopted in the plan | 8 | `progress.md` still needs the matching edit and the branch names. |

Also folded in, from Eric's restatement of 2026-11-30 ("we just dont want to have the library
track nuisance estimators"): sections 0, 1, 3.6, 3.7.2, 3.7.6, 4, 6.1, 7, 8 and 9 drop the
`in_sample_network` qualifier and its code from PR A and B.
