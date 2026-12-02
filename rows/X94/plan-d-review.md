# Review of `rows/X94/plan-d.md` rev 1 (Opus, medium effort, read-only, 2026-12-02)

Reviewer read plan-d, `joint-interval-diagnosis.md`, `sc-diagnosis.md`, `progress.md`, plan.md 2.1 to
2.4, `sources-dltmle.md`, `guide/studies.md`, and cleverly-tmle `claude/project-thread-3i7y6h`
(b6809b28b): `transformer.py` (`fit_panel`, `joint_loss`, `_joint_seed`), `joint.py`, `sequential.py`
(`_fit_regimen_crossfit`, `_pooled_targeting`, `pooled_node_inputs`, `_targeted_step`,
`_pseudo_outcome`, `constant_nodes`, `boundary_cells`, `StitchedInitial`), `estimator.py` around
`_validate_joint_learner`, the joint call site and the truncation replay, `_support.py`'s joint key,
`validation/longitudinal.py:1488-1540`, the S-c law, `Margins`, and `dr-tmle/theorem.md` (rows
535-538, section 669 on). Code locators in the plan verified.

Verdict: **amend, then implement.** Direction sound; D1 identity correct; D2 cannot affect validity;
D3's after-fitting combination of two cross-fitted candidates is defensible. Gaps below.

## Blockers

- **B1. Stacked `StitchedInitial` fields unspecified.** The point estimate reads only `initial[t]`,
  but `_targeted_step` stores `regression_target`, `constant_folds`, `diagnostics`, which feed
  `constant_nodes`/`boundary_cells` (inference status, boundary variance supplement), `validate()`,
  and the truncation replay (`estimator.py:12723`). Fix: `regression_target[t] =
  _pseudo_outcome(data, where(at_risk(t+1), Q̃_{t+1}, filler), t)` (`Y_k` at horizon);
  `constant_folds[t]` = union of the candidates' constant folds, the stacked value there is the
  constant, those rows are excluded from the weight's loss; clip both candidates' logits (e.g. to
  the targeting's `alpha` bound) before combining (a 0/1 constant has infinite logit); `diagnostics`
  empty, candidate records go to the stack record; `JointFit.stitched` holds the stacked cells so a
  replay re-targets what was targeted. Tests for each.
- **B2. Single-fold path.** The joint path accepts one fold and `fit_regimen` routes `stitched` to
  the cross-fit path on one fold; both candidates would be in-sample and the selector prefers the
  overfit one. Fix: refuse `joint_initial="stack"` on one fold, with reason and test.

## Majors

- **M1.** Section 0's "the influence curve and its variance are right" contradicts `theorem.md`
  (rows 535-537, "A parametric mechanism makes the interval conservative") and `sc-diagnosis.md`:
  with Q error and estimated g, the plug-in variance overstates the variance by the projection
  term; that is J's 8-16% excess. Rewrite: both the bias (remainder) and the SE excess (missing
  g-projection) are symptoms of Q error; a variance-only fix removes the second and leaves the
  first. Carry into S-d: residual Q error keeps JS's SE ratio above 1.
- **M2.** λ-recursion by multiplication computes `0·x` on masked positions (NaN possible in
  fully masked attention rows). Build λ-targets with `torch.where` on `F_{t+1}` and `Y_t`; unit test
  with NaN/sentinel in masked later positions (event at t, censored at t+1).
- **M3.** Empirical-process term: `O_P(n^{-1})` does not follow (boundary `w* = 0`, flat risk when
  both converge); "VC index 2" is loose; `w` solves no score. State `o_P(n^{-1/2})` under (a)
  `ŵ → w*` with L2 continuity or (b) shrinking L2 diameter; cite a Lipschitz-in-parameter bound
  (van der Vaart and Wellner 1996 Thm 2.7.11; van der Vaart 1998 Ex 19.7); pooled ε is the
  precedent; a finite grid for `w` helps.
- **M4.** Oracle claim too strong: vdL-Dudoit-vdV 2006 Thm 1 is finite candidates, bounded loss;
  `Z̃_t` depends on the selected `Q̃_{t+1}`, and neither candidate regresses `Z̃_t`. Fix: clip, finite
  grid, state per-node "within O(log K / n) of the better candidate's CV risk against the common
  target", call the end-to-end rate heuristic, record why candidates are not refit to the common
  target (keeps each fold's initial a function of its training rows).
- **M5.** Support key must not carry learner settings (`guide/studies.md`, X129): key on
  `("joint_initial", "stack")` only; `td_lambda`, `n_networks` stay out. Under the stack the S
  learners must appear in `_longitudinal_nuisance_learners` / the learners map so
  `_adaptive_qualifiers` sees them; test.
- **M6.** XS3 on KS is blind (zero remainder whatever Q̃ in regimen form). Host on JS or an M-type
  arm with a declared detectable shift, or make it a unit test.
- **M7.** XS2's expectation is stated for K-type arms though defined on JS. On JS forcing the worse
  candidate should reproduce JI's bias: gate on a paired shift toward JI at a pilot-declared size.
- **M8.** KS's nonzero-weight requirement is not a witness (swaps pass it; S may be near-exact so
  `w ≈ 0` with no defect). State KS's role accurately (form-breaking errors); drop the gate or
  report it.
- **M9 (S1).** "JI can share J's first member" is false (different λ, different loss). Delete.
- **M10 (S2).** No screen of the gated arm; no arm separating stack from S alone. Screen JS on a
  fresh stream before declaring; add reporting arms JS0 (`w ≡ 0`) and JSm (main-terms S, worse
  than the network at early nodes) to witness selection in both directions.
- **M11 (S3).** Seed reuse: S-d needs its own named stream (law and truths reusable); refit J or
  cite S-c.
- **M12 (S4).** Two-sided gate without the predicted direction: after the pilot state JS's
  predicted SE ratio and bias, choose two-sided vs conservative reading on evidence, report pass
  probability for 12 calibration cells with family-wise ≥ 0.95.
- **M13 (S5).** Cost basis: measure one S-d replicate under runner thread settings
  (OMP_NUM_THREADS=1; S-c measured 165 CPU-s per replicate); state per-draw CPU-s, pilot and
  projected primary CPU-h at at-target R (S-c's was 3,600).

## Minors

- m1: name alternatives (JG bias rests on 120 draws; shared trunk = theorem row 538 regime;
  truncation) and why they do not change the remedy; report JG's g_error.
- m2: use plan 2.2's remainder form (`∫V_{t+1}(η̂)dη − Q̂_t`); it motivates the `Z̃_t` loss.
- m3: λ exact-law test uses an oracle V; add a mutation dropping `C_{t+1}` from `F`; finite law
  needs nonzero effect at t+1, deviation and censoring probabilities.
- m4: the λ identity needs no identification assumption; give the end-of-study variant;
  "`constant_folds` computed on the horizon node only" is false (survival all-event folds).
- m5: specify the internal ensemble: one object per fold, members tuple with per-member records,
  `NetworkDiagnostics` member index, factories/`train_fn` per member, per-member optimizer state,
  member seeds via `SeedSequence(seed).spawn` with member 0 = seed (bit-for-bit at m = 1); folds
  share one seed today; one validation split per fold.
- m6: screen logit averaging before declaring.
- m7: refuse `joint_initial="stack"` without `joint_learner` and on SDR/IPSI/subclasses;
  `_validate_joint_learner` call sites `estimator.py:7210`, `:10559`; `fit_regimen` docstring;
  roles and cost accounting count S learners; `keep_learners` files S's fold learners; measure the
  default library's cost.
- m8: canonical claim conditional on S-c's resolution; docs state J's measured bias with its
  conservative SE; update `tests/unit/test_x94_sc_reading.py`'s docstring.
- m9: preset name should be descriptive (`full_path_ensemble()`), not `improved()`.
- m10: missing tests (single fold, refusals, stacked fields, replay, key/qualifiers, λ NaN and
  censoring mutation, a `w ↔ 1 − w` mutation on a law with one exact candidate, member filing, S-d
  pass-probability design test).
- m11: no compatibility code; good.

# Re-review of rev 2 (Opus, medium, read-only, 2026-12-02)

**Verdict: implement.** B1, B2, M1 to M13 resolved (the reviewer checked the constant-fold union
for conflicting constants and found none possible). New minors m-a to m-g are listed with their
fixes in plan-d.md section 11.
