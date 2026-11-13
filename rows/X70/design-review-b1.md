# Design review: `hazard-time-varying` (X70 part (b1))

Reviewed 2026-11-13 against local branch `x70-part-b1` in `/home/user/x70-b1`, study commits
8725808..fc7cfe0 on top of 8978098. I read plan X70 (section 5's (b1) row and the derivation
after it, rev 2.7, rev 3.3), the implementer notes (`/home/user/x70-b1-notes.md`, the study
sections), `method-benchmarking.md`, `testing-strategy.md` and the precedent reviews
(`design-review-a.md`, `-c.md`, `-d.md`). I changed no study code. On the branch's sources
(`PYTHONPATH=/home/user/x70-b1/src`), the design test passes: 40 passed and 15 skipped because no
pilot is committed, in 24 s at `-n 2`. I ran only exact-law sums, exact-sample fits and single
draws. The scripts are in
`/tmp/claude-0/-home-user/b976697b-405d-51bb-8295-65273d3dc964/scratchpad/b1rev/`:
`held.py` (held-cell counts), `kurt.py` and `infl.py` (influence-curve shape), `witness.py`
(exact-sample plug-in and targeted limits for six learner configurations on all three laws), and
`cfmiss.py`/`cfmiss2.py` (continuation lookups).

## Verdict

**Fix then run pilots.** Nothing calls for a redesign. The laws, truths, bounds, sizing rules,
seeds and run form are sound. Findings 1 to 4 change which pilot labels run or what they record,
so they must be fixed before any pilot starts. Finding 1 is a missing witness that CLAUDE.md
requires. Findings 2 and 3 are the two failure modes that design-review-a found on part (a). Here
they are smaller, but they are not guarded. Findings 5 to 10 must be fixed before the declaration
commit, and the nits can go in with them.

## Answers to the brief

**1. Support-key deviation.** The diagnosis is right. `longitudinal_key` has no axis that tells
a held hazard fit with covariates after baseline from one without them. So `G31.survival`,
`G31.competing` and `G32.survival` cover the (b1) fits, and only `HAZARD_TIME_VARYING_CONDITION`
keeps them `experimental`. `test_the_key_needs_an_axis_for_covariates_after_baseline` pins this.
Declaring the G63 rows in the runner until the study is registered is the right interim step,
since `test_support_rows` requires registered evidence.

The right registration path is a new key value, set only on the hazard path. Add an entry to the
key's `options` tuple, such as `("later_covariates", bool)`, computed as
`survival_model == "hazard" and later_covariates(data)`, with `long_row(..., later_covariates=False)`
as the default. A qualifier string in `qualifiers` would also work, since that axis is compared
for exact equality. Every existing row gets False, which is correct: before (b1), H2 refused
every hazard fit with covariates after baseline, and the iterated-mean path keeps False whatever
its design. No existing row therefore changes key. The G63 rows then pass True. Removing
`HAZARD_TIME_VARYING_CONDITION` must happen in the same change as the new axis, never before it.
Otherwise G31 and G32 would license (b1) fits that this study has not covered.

The study design needs three small things now (finding 8): the rows must say what the axis
cannot, the band kind must match the gated band cells, and the collision test must state what it
will become.

**2. Added labels and one-contrast robustness.** The `crossfit` calibration label and the
`ic_gap` label are both justified and cheap (about 2.7 core-hours and 0.1 core-hours). The
one-contrast robustness design leaves three gaps (findings 1 and 4):

- No cell witnesses the covariate (continuation) term on any law. This is the important gap.
- The two-cause soft-label panel has no robustness witness.
- The modified treatment policy's ratio, multiplied by the retention that reads $L_k$, has no
  robustness witness.

The cross-fitted stitch cannot be witnessed at the study level. With parametric learners, an
in-fold stitch and an out-of-fold stitch have the same limit, so that check stays with the unit
tests, and a Limitations row should say so.

**3. +4.22 for both controls.** Not a coincidence. Both numbers measure the same quantity, and
`witness.py` shows the mechanism:

| `one_cause_contrast`, exact sample | untargeted plug-in | targeted |
| --- | --- | --- |
| hazard and continuation without $L$, censoring correct (`mechanism_correct`) | +4.225 SE | -1.3e-7 SE |
| hazard without $L$, continuation correct | +4.225 SE | -1.2e-7 SE |
| hazard correct, continuation without $L$ | **+1.369 SE** | -7.6e-8 SE |
| everything without $L$ (`both_wrong`) | +4.225 SE | +4.216 SE |

In `both_wrong`, every factor the walk reads is a function of $(W, A)$: the treatment model, the
censoring model without $L$, the hazard and the continuation. The fluctuation directions
therefore lie in the span of the $(W, A)$ functions. The initial logistic fit already nearly
solves those score equations, because it has four parameters over 16 strata, so it is close to
saturated. The walk then barely moves the estimate, and the targeted fit stays at the plug-in
(4.216 against 4.225). Both controls therefore measure one bias: the bias of treating dropout as
missing at random given $(W, A)$ when it reads $L_k$. They remain valid controls. Each must fail,
and each does so by a wide margin. They are not two independent witnesses, though, and the page
and the red-cell readings should not present them as two.

The second row has a further consequence. With a hazard that omits $L$, the untargeted
continuation reproduces a function of $(W, A)$ whatever its own learner. The bias is removed
entirely by the hazard fluctuation with weights that read $L_k$. The covariate term is zero
before targeting and stays near 1e-7 (notes deviation 10; plan rev 3.3: "makes the covariate term
exactly zero before targeting (measured 8e-17)"). So `mechanism_correct` and the targeted
necessity arm cannot detect a broken covariate term. Finding 1 follows from this.

Positivity is fine. The smallest product of treatment probability and retention is 0.031 to
0.064, which the design test recomputes. That is at least three times the default bound of 0.01,
so the largest weight is about 32.

**4. Truths and bounds.** These are independent enough. The truth has three routes:

- the law module's backward recursion;
- the test's own forward sum over covariate paths, to 1e-14, written separately with no shared
  helper;
- an exact-sample fit with the true learners, to 1e-7.

The bound is the law module's EIF, checked against the estimator's exact-sample influence curve
row by row to 1e-5, and centred to 1e-12. The two codes share only the law's parameters. During
the run, the empirical SD over 4,000 calibration draws against the bound (the efficiency-ratio
band) is a route that shares nothing. One weak point remains:
`test_a_large_draw_matches_the_support` compares only each column's marginal mean between the
vectorized `draw` and the enumerated support. A draw that read $L_{k-1}$ where it should read
$L_k$ in the dropout could keep marginals close (nit 11c).

**5. SparseInfluenceWarning.** Recording it is harmless, because no verdict reads
`unexpected_warnings`. The premise behind the excuse is wrong, though (finding 9). The warned
estimates do carry verdicts:

- The gated `simultaneous_coverage` bands read every estimate of `one_cause` and `competing`.
- Every primary row reads every estimand, and the red-cell reading calls any red primary row a
  defect suspect.

The node-1 risks have Kish sizes of 20 to 24 and skewness of 9 to 10. The package's own
Edgeworth loss is 0.008 to 0.010 per node-1 risk (`infl.py`), and `never @ t=5` sits at a
relative SD of 0.1207, just under the 0.125 threshold. The primary coverage floor of 0.90 absorbs
a loss of 0.01, so the primary rows are safe. The joint band is not shown to be safe (finding 2).

**6. Sizing.** The calibration rule is the arm-pooled rule over eight arms at a ratio-one pilot,
which gives 4,000, and `test_the_calibration_replicates_follow_the_pilot` replaces it with the
pilot's value. The primary rule is `primary_replicates` with bias groups, and the wrong-learner
rule is rev 2.7's, pooling `fits_differ_mechanism_correct`. All three are pre-committed and coded
correctly. Two rules are missing (findings 2 and 6):

- The joint band has neither a pilot nor a pass-probability rule.
- A partial commit of the calibration pilots, or of the two wrong-learner labels, leaves nothing
  checked.

**7. Fix-12.** No effect on this study. No study module sets `markov_order` (grep). H32 refuses
it on the hazard path, and the iterated-mean comparison fits (`iterated_fit`) never pass it, so
the Markov-window branch of `history_design` is never reached. I could not inspect 742e0762,
which is not in the local clone. If the branch is rebased onto a main that contains fix-12, run
the design test and a three-draw `fits_differ_one_cause` smoke afterwards, in case fix-12 touched
the non-Markov path (nit 11e).

**8. The rest.**

- *Cost.* My recount from the noted timings matches the notes: about 23 core-hours for the pilot
  and about 25 for the study. The fixes below add about 3 to the pilot and, net of the reused
  fits in nit 11a, about 4 to the study, giving about 26 and 29, or 44 with a 1.5× margin. The
  wrong-learner timings on `competing` and `three_arm` are my estimate (twice the correct fit,
  as on `one_cause`), not measured.
- *Seeds.* Distinct. The test covers primary, property and pilot streams and the registered and
  sibling records. `hazard-multinode` (SEED 20261115) is on another branch and does not collide
  (nit 11d).
- *Clause bindings and allow-lists.* 19 binding rows plus one reason row for the n = 1,000
  coverage clause, matching hazard-mtp. `UNCOMMITTED_MODULES` and `SYNTHETIC_MODULES` are
  extended.
- *Red-cell readings.* Mostly complete. Two are missing (finding 7) and one misattributes the
  covariate term (finding 1).
- *Coherence reading SE.* Acceptable for an unverdicted reading (nit 11b).

## Findings

### 1. Should-fix before the pilots: no study cell can detect a broken covariate term, and the red-cell reading says the targeted necessity arm can

**Evidence.** See the table under answer 3. In every configuration the study runs:

- If the hazard is correct, the hazard term is zero.
- If the hazard omits $L$, the covariate term is zero before targeting, and 1e-7 after (notes
  deviation 10).
- If both learners are correct, the term is second order.

A dropped or wrongly signed continuation fluctuation would therefore leave every gated cell green.
At most it would slightly mis-scale the SE through the influence curve, which is computed apart
from the walk. Yet `regenerate.py` says: "A red `targeted` arm is a defect suspect of the
covariate term: the exact-law tests detect each mutation of it." The configuration that does make
the covariate term carry the correction is rev 3.3's detection case: a hazard that reads $L_k$
and a continuation without $L$. On the study's own law, with the correct mechanism, its plug-in
misses by **+1.369 efficiency SEs** on `one_cause_contrast` (+0.80 on `competing`, +1.15 on
`three_arm`), and the targeted fit returns the truth to 8e-8. With the hazard correct, the walk's
hazard term is zero, so the only correction is the covariate term. If that term were dropped, the
estimate would stay near the plug-in. The unit-test analogue misses by 3.1e-2, against 0.033
here.

**Fix.**

- Add a positive `double_robustness` arm `one_cause_contrast__continuation_wrong`, with hazard
  `LastL(Logistic())`, continuation `NoL(CellMeans())` and correct censoring. This needs a fifth
  entry in `learners()`, which today couples hazard and continuation.
- Add `test_every_positive_limit_is_the_truth` coverage for it, and an exact-law test that its
  plug-in gap is +1.37 SE (so that the term is nonzero).
- Size the arm with rev 2.7's rule from a new pilot label `wrong_learner_continuation` (800 draws,
  about 0.45 core-hours). The cell is about 0.7 core-hours.
- Rewrite the necessity bullet in `regenerate.py`, the page and the module docstring. The
  `mechanism_correct` and necessity arms witness the hazard fluctuation with weights that read
  $L_k$. The new arm witnesses the covariate term.

### 2. Should-fix before the pilots: the gated joint band is not piloted and has no pass-probability rule

**Evidence.**

- `simultaneous_coverage` gates `one_cause_curve` (15 estimates) and `competing_curve` (24
  estimates) at [0.92, 0.98].
- The calibration pilot fits with `simultaneous=False` (`_estimate_rows`, through
  `records.hazard(fit_label, frame)`), so it never sees the band.
- No design test reads joint coverage, and no red-cell reading names the family.

Each band contains the node-1 risks (Kish 20 to 24, skewness 9 to 10, Edgeworth loss about 0.009
each). Their pointwise losses do not average out of a maximum. At 4,000 replicates, a true joint
coverage of 0.93 gives a 99% Clopper-Pearson lower bound near 0.920, so the cell fails about half
the time. This is the case design-review-a's re-review (R1) required a rule for.

**Fix.**

- Fit `calibration_one_cause` and `calibration_competing` with `simultaneous=True`, as the
  declared fits do. Record per draw `joint_band` (every estimate covered by the band) and
  `joint_pointwise`.
- Add a design test fixed before the pilot is read. At the pilot's joint coverage p̂ minus one SE
  and at p̂ plus one SE, the probability that the 99% Clopper-Pearson interval at
  `CALIBRATION_REPLICATES` lies inside [0.92, 0.98] must be at least 0.90. A reading of "the
  interval overlaps the band" is not enough.
- If the rule fails, the declaration stops for a diagnosis. The band is not widened, and
  `CALIBRATION_REPLICATES` is not raised after the reading unless the rule itself said so in
  advance.
- Add a red-cell bullet for the family (finding 7).

### 3. Should-fix before the pilots: a held cell is possible, unguarded, and fatal on every path

**Evidence.** Here a held cell is an (arm, node, cause) panel cell whose followers carry no event.
The continuation sub-nodes cannot be held: their fractional events come from logistic hazards,
so they are positive. The cells that can be held are the observed node hazards at sub-node 0.
The `cells` key is the treatment level (`node_slots` in `hazard_backward.py`). When a cell is
held, `_regimen_fits` flags the node (`hazard_constant_nodes`), and the estimate gets status
`constant_node_plugin`. As on part (a):

- `estimate.ci` raises `CapabilityError` in `subject_rows`, `_paired_row` and the pilot's
  `_estimate_rows`;
- `joint_coverage_rows` raises `AssertionError` on the banded calibration fits;
- both classes are in `cleverly.validation._failures.FATAL`;
- the pilot writes a `refusal` row, and `test_the_calibration_replicates_follow_the_pilot`
  asserts that none exists.

No code path calls an equivalent of part (a)'s `refuse_held_cells`, and no design test sums the
risk. `held.py` computes the exact probability of no event among the n units for every (arm,
node, cause). The rarest cell is arm 2 at node 1 on `three_arm`, with mass 0.00647 per unit.

| fit set | n | held per fit | expected held fits |
| --- | --- | --- | --- |
| `calibration_three_arm` pilot | 2,000 | 2.85e-6 | 0.023 |
| `interval_calibration` `three_arm` | 2,000 | 2.85e-6 | 0.011 |
| primary `three_arm` | 2,000 | 2.85e-6 | 0.007 |
| `root_n_and_efficiency` `one_cause` n_1000 | 1,000 | 8.75e-6 | 0.007 |
| every other fit set and pilot label | 2,000 to 40,000 | at most 6.5e-11 | below 1e-6 |

The study-wide total is about **0.048**. So P(at least one) is about 4.7% for some fatal stop or
pilot refusal, and about 2.3% for the three-arm calibration pilot alone. That is about 300 times
smaller than on part (a) before its fix, but the failure is not recoverable. It would stop a run
of about 30 core-hours, or fail the declaration on a draw that says nothing about calibration.
The cross-fitted fits do not change this: the pooled pass builds its panels on all n rows, and the
per-fold hazard fits use 1,600 rows, with a held probability below 1e-8.

**Fix.** Take part (a)'s fix as is:

- In `fit_recorded`, raise a `RECORDED` exception (part (a)'s `HeldCellError(DataError)`) when
  any reported estimate's inference status is not `influence_curve`. Use the same check in the
  pilot, and have it write a `held` column rather than `refusal`.
- Bound held draws in `_kept` at floor(0.01 R). Give labels under 100 draws an allowance of at
  least one (design-review-a R2).
- Add a `TestTheHeldCells` that sums the expected held fits over `FIT_SETS`, the primary
  scenarios and every `PILOTS` label at its own n, and asserts the total is below a declared
  value, say 0.1.
- Correct the Limitations row ("no cell is empty at n = 2,000") to state the expected count and
  the route.

### 4. Should-fix before the pilots: the two-cause panel and the policy ratio have no robustness witness

**Evidence.** These are the exact-sample limits from `witness.py`:

| law | `mechanism_correct` plug-in | targeted | `continuation_wrong` plug-in |
| --- | --- | --- | --- |
| `competing` | +3.203 SE | +2.3e-7 SE | +0.80 SE |
| `three_arm` | +3.626 SE | +2.2e-8 SE | +1.15 SE |

In the calibration fits the learners are correct, so the walk's corrections are second order. A
wrong second-cause clever weight in the soft-label panel would not show in `competing`
calibration. Neither would a wrong ratio $g^d / g$ multiplied by the retention that reads $L_k$
in `three_arm` calibration. Each of these is (b1)-specific code that the siblings' studies do not
exercise:

- hazard-mtp covers the policy ratio without $L_k$;
- hazard-msm and hazard-multinode cover two causes without $L_k$.

The unit tests have exact-law mutation cases for both, so CLAUDE.md's rule is met at the unit
level. But the study claims rows `G63.held.competing` and `G63.held.mtp`, whose robustness
would then rest on calibration alone.

**Fix.**

- Add positive `double_robustness` arms `competing_contrast__mechanism_correct` and
  `three_arm_contrast__mechanism_correct`, each sized by rev 2.7's rule from new 800-draw pilot
  labels `wrong_learner_competing` and `wrong_learner_three_arm`. That is about 2.3 core-hours of
  pilot and about 3.5 of study.
- Their exact-sample limits join `test_every_positive_limit_is_the_truth`.
- If the owner declines, the page's Limitations table and the two G63 rows must say that their
  robustness rests on `tests/unit/test_hazard_time_varying.py` alone.
- The cross-fitted stitch cannot be witnessed this way (answer 2). Say that in Limitations too.

### 5. Should-fix: `final_score` dilutes a stalled node walk

**Evidence.** The backward record's `score` and `score_scale` are share-weighted sums over the
node walks (`hazard_backward.py:1068-1077`). `final_score` takes max |summed score| / summed
scale. One node walk's miss is therefore divided by the scale summed over as many as five nodes,
and node scores of opposite sign cancel. A node walk stalled at a relative score of 3e-6 can read
below `STALLED_SCORE` (1e-6). The fit then keeps its rows as "converged at the reporting floor"
when the rule says it is a lost replicate. `converged` itself is correct (all node walks).

**Fix.** Read `max(record.trace)` in `final_score`. The trace holds each node walk's own final
relative score (notes deviation 4). Alternatively, take the max of `final_score(node)` over
`record.nodes`.

### 6. Should-fix: a partial pilot commit leaves the counts unchecked

**Evidence.**

- `test_the_calibration_replicates_at_a_calibrated_pilot` skips as soon as any `calibration_*`
  label is committed.
- `test_the_calibration_replicates_follow_the_pilot`,
  `test_the_primary_replicates_follow_the_shared_rule` and
  `test_the_positive_arms_follow_the_calibration_pilot` call `pytest.skip` for the first label
  that is missing.
- `_wrong_learner_errors` skips if either of its two labels is missing.

With one of four calibration labels committed, nothing checks `CALIBRATION_REPLICATES` or
`PRIMARY_REPLICATES`, and the suite stays green.

**Fix.** When `CALIBRATION_PILOTED` is true, assert that every `calibration_<fit>` label is
present with `CALIBRATION_PILOT_DRAWS` draws, and fail with the list of missing labels. Do the
same for the wrong-learner pair, and for the new labels of findings 1 and 4. Skip only when no
label of the group is committed.

### 7. Should-fix before the declaration: missing and wrong red-cell readings

`regenerate.py` has no reading for `simultaneous_coverage` (read it like calibration, at its
pilot), for `power`, or for the claimed ladder rungs (n = 2,000 and n = 8,000) and `root_n_rate`.
Only the n = 1,000 rung is addressed. Add those readings, correct the necessity bullet
(finding 1), and add bullets for the new arms of findings 1 and 4 and for held draws
(finding 3). The both-wrong and untargeted bullets should say that the two controls read the
same +4.2 SE bias (answer 3).

### 8. Should-fix before registration: settle the support path now, in the rows

- Record in the runner's `G63_CELLS` comment, and on the page, the chosen axis: the
  `later_covariates` option, set only on the hazard path (answer 1). Also record that removing
  the condition and adding the axis land together.
- Add a check to `test_the_key_needs_an_axis_for_covariates_after_baseline`, or a sibling test,
  that `declared_support_rows()` names the axis value once the axis exists, so that the collision
  test flips rather than passes vacuously.
- The declared rows take the default kinds `_LONG_WALD`, yet the study gates bands on
  `one_cause` and `competing`. Either give `G63.held.in_sample` and `G63.held.competing`
  `_LONG_BAND`, so the gated band licenses something, or drop the band cells.
- The key cannot tell a binary Markov $L_k$ from a continuous, multivariate or non-Markov one,
  nor `static` from `rule` or known-policy regimens on a held design. The rows already list only
  `static` and `mtp`. Give each row a `limits` entry for the covariate type and law the evidence
  covers.

### 9. Should-fix (small): the SparseInfluenceWarning excuse rests on a wrong premise and parses a truncated message

`EXPECTED_WARNINGS` says the gated estimates are at the last node. The band and the primary rows
are gated too, and they read the warned node-1 risks (answer 5).

The excuse also matches names in the warning text, which lists only the first five flagged
estimates and then says "and N more" (`inference/sparse.py`). Estimates are listed risks first,
contrasts last, so in a draw with six or more flagged estimates, a flagged gated contrast is not
named and is excused.

**Fix.** Record each gated estimate's Kish size and relative SD from
`result.diagnostics.influence()` as row columns, and stop parsing the message. Correct the
rationale in the runner and `regenerate.py`: name the band and the primary rows, give the node-1
Edgeworth loss (about 0.009), and refer to the band's pilot rule (finding 2).

### 10. Should-fix (small): the Limitations table omits what the evidence does not cover

Add rows for:

- `targeting="one_step"` only (the per-horizon algorithm is refused, H28);
- static regimens and a node-1 modified treatment policy only (no rule or known policy on a held
  design, although the plan puts them in scope);
- scalar binary Markov $L_k$;
- no weights, clusters or node bounds;
- the cross-fitted stitch resting on unit tests;
- if finding 4 is declined, robustness on `competing` and `three_arm` resting on unit tests.

`method-benchmarking.md` asks every evidence row to say what it does not cover.

### 11. Nits

- **a. Duplicate fits.** `targeting_necessity` refits the `mechanism_correct` configuration on its
  own stream ("wrong_learners"), 1,200 fits, about 1.5 core-hours. `power` refits the calibration
  configuration, about 0.4 core-hours. Part (a)'s re-review moved necessity onto the DR
  `mechanism_correct` fits and power onto the calibration fits. Do the same, or say in the
  docstring why this study keeps separate streams.
- **b. Coherence and decrease rows.** These record `truth = 0`, but the true values are negative.
  The largest excess is about -S(T), and the hazard fit's excess is ≤ 0 by construction. So their
  bias and coverage summaries carry no meaning, and the SE is that of the selected (regimen,
  horizon), which ignores the selection. That is acceptable for a reading with no verdict. The
  page should report only the share above zero and the largest value, and call `truth` a
  reference.
- **c. Joint check of the draw.** Strengthen `test_a_large_draw_matches_the_support` with a joint
  check: map 200,000 draws to support points with `_keys` and compare frequencies with
  `probs`, for example by a chi-square over the points with expected count ≥ 5.
- **d. Seed test.** The seed test does not include the `ic_gap` streams, which take five
  arguments. Add `hazard-multinode` to the sibling list when part (a) merges.
- **e. Fix-12 rebase.** After rebasing onto a main with fix-12, rerun the design test, a
  three-draw `fits_differ_one_cause` smoke and the no-movement gate before the pilots.
- **f. `outcome_correct` sizing.** The arm is sized from the `both_correct` pilot reading
  (`test_the_positive_arms_follow_the_calibration_pilot`). Its own finite-sample bias, with wrong
  censoring weights in the walk, is not piloted. At 1,200 replicates the tolerated bias is 0.108
  SD, so the risk is small. Say that the reading is a proxy.

## Order

1. Before any pilot, fix findings 1 to 4 and 6, with their design tests. Findings 1 and 4 add
   pilot labels, finding 2 changes the calibration pilot fit, and finding 3 changes what the
   pilot records. Finding 5 changes a recorded column, so fix it before the pilots too.
2. Run the pilots one label at a time, about 26 core-hours:
   - the four `calibration_*` labels (8,000 draws each; `one_cause` and `competing` banded);
   - `wrong_learner_one_cause`, `wrong_learner_continuation`, `wrong_learner_competing` and
     `wrong_learner_three_arm` (800 draws each);
   - the three `fits_differ_*` labels (200 draws each);
   - `ic_gap`.
3. Set the counts from the design tests that stop skipping. Fix findings 7 to 10 and the nits, and
   then make the declaration commit with no skipped design test.
