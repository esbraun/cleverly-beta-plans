# Fix-9 implementation review 5: rule (a) and pilot set C (360eff5e, ed4be08e)

These commits are on cleverly-tmle `claude/project-thread-3rxpsh`, on top of `cf1fc429`. The plans
files reviewed are uncommitted: `plan.md` rev 3.6, `progress.md` and `runner-brief-pilots-C.md`. I
worked in fresh `git archive` copies of `ed4be08e`, `cf1fc429` and `5b6867c5` (the code set B's
density labels ran on). My probes and their outputs are in `probes/impl-review-5/README.txt`.

## Verdict

**Changes requested: one blocking finding (B1) in the code, plus one study defect (S1) that must be
fixed before `hazard-mtp` is regenerated.**

- Rule (a) is implemented as described, and it reproduces my review-4 table.
- B1, B2, N1, N2 and N4 of review 4 are resolved.
- Brief C reruns the right labels, and the grid audit now covers every pilot label that reads the
  grid.
- No gate was eased.

The blocker is that rule (a) adds two masks, the declared-atom exclusion and the piece-membership
restriction on the images, and no test notices if either is removed. Each one carries a large
effect on a nonzero case.

**Tests run on the `ed4be08e` copy:**

- `test_classifier_policy_steps.py`, `test_mtp_declared_support.py`,
  `test_mtp_density_tails_study_design.py` and `test_documentation_prose.py`: 104 passed, 1
  skipped, 2 failed.
  - The two failures are `test_the_whole_study_passes_with_090` and
    `test_each_calibration_arm_passes_with_090_or_is_extended`. Both say
    "calibration_classifier_G: plug-in 0.894; extend by 400".
  - They fail identically on `cf1fc429`. This is the extension that is still pending, not a
    regression.
- 17 related classifier-route files, the review-4 set plus `test_hazard_mtp.py`: 846 passed.

## Blocking

### B1. The two new masks in rule (a) have no witness

`observed_bounds` in `src/cleverly/interventions/policy.py` drops rows at a declared atom
(`off_atom`). It also counts an image only where the row lies inside its piece
(`reached = inside[seen]`). I removed each mask in turn. Each mutation passes all 155 tests in
`test_classifier_policy_steps.py`, `test_mtp_atoms.py`, `test_mtp_component_atoms.py` and
`test_mtp_declared_support.py`. Both masks matter a great deal:

| witness case (probe) | head | mask removed |
| --- | --- | --- |
| atom at 0 on 25% of rows, continuous part `1 + Exp(1 + W/2)`, the atom held, `+0.5` above it (`atom_edge.py`, 5 draws): RMSE on continuous rows; mean fitted ratio on `[1, 1.5)`, where the truth is 0 | 0.033 to 0.114; 0.000 | 2.37 to 5.80; 0.50 to 0.53 |
| `Piecewise`: `Shift(-1)` below 0, `Shift(+1)` from 0, law G with W11b's moved maximum (`inside_witness.py`, draws 0 to 4): `r_n/r0` at the held-out maximum | 0.49 to 1.34 | 0.000 to 0.004 |

**Why each fails.**

- Without the atom mask, the minimum is the atom at 0. The step then sits at 0.5, and the
  atom-indicator rule drops it, so the edge step at 1.5 is lost.
- Without the inside mask, the down piece's formula `x + 1`, read at rows above its piece, passes
  the top. The up piece's column then zeroes the held-out maximum, which is W11b's collapse again.

CLAUDE.md asks for a nonzero witness or a mutation control whenever a mask can disappear. Both
probes are cheap, at n = 2,000 and n = 400 with a logistic classifier, and can become W11b tests
with these mutations as their controls.

## Must be fixed before regenerating `hazard-mtp`

### S1. `DoseOnlyRatio` returns a constant ratio of 1, not a dose-only classifier

The only user is `tests/studies/canonical_hazard_mtp.py:343`. It is the wrong mechanism on the
classifier fit labels `gaussian_classifier`, `gaussian_crossfit` and `vector`, under the
`outcome_correct` and `both_wrong` configurations. No unit test and no `mtp-density-tails` cell uses
it.

**What it reads.** `_features` takes `X[:, -1:]`. The classifier's design has put the dose first
since `DoseOnlyRatio` was introduced (`d6fc37ed`, design `[dose, h]`; now `[A, atoms, steps, H]`).
So it has always read the last history column. That column is identical in the observed and the
policy halves of the stack, so the fitted probability is exactly 0.5 and the ratio is exactly 1
(`doseonly.py`: u from 0.5 to 0.5 on both labels).

**Consequences.**

- The committed `hazard-mtp` cells hold no wrong *dose* classifier. They hold the unweighted
  case, ratio ≡ 1.
- `docs/technical-reference/method-evidence/hazard-mtp.md:74`, `canonical_hazard_mtp.py:319` and
  `hazard_mtp_properties.py:54` all say "a classifier on the dose alone". That is false.
- A double-robustness rescue holds for any wrong ratio, so the committed verdicts are probably
  still right. But ratio ≡ 1 is the weakest possible wrong mechanism, and the evidence describes a
  different one.

**Why fix it now.** Fix-9 does not change these cells: the learner ignores the step columns, so a
regeneration reproduces them. But `hazard-mtp` is on this row's regeneration list. Regenerating
with the defect would re-commit a description CLAUDE.md treats as a false claim. Fix it first:
select the dose column by its position in the block (column 0 on `gaussian`; the dose's own column
in the vector design), then regenerate once. That costs no extra run. The alternative is to rename
the learner and re-describe the cells as "ratio fixed at 1".

**Doc to update with the regeneration.** Line 66 of the same page says the correct `RatioLogistic`
reads "`W1`, `W2` and the dose". Under rule (a) it also receives a step column at some nodes:
`hazard_steps.py` shows a `(4000, 4)` design `[A, step, W1, W2]`, against `(4000, 3)` on
`cf1fc429`. The step brings no new convergence problem: the same unexpected
`SparseInfluenceWarning` appears on draws 0 and 2 on both trees.

## Non-blocking

**N1. Brief C: two statements are slightly off.**

- *Gcap does not move.* Under `Shift(1, cap=3.30)` the up piece's inside term already needs
  `x < cap`, so the upper bound the parent read never binds. Rule (a) and the pilot rule give the
  same columns by construction, and the implementer's own `steps_identity.txt` shows
  `rule-a==parent True` for Gcap. Rerunning `classifier_Gcap_n2000` costs 0.72 CPU-h and serves as
  a reproduction check, but the stated reason, that the one-sided bound moves it, is wrong.
- *"Reproduces its old row exactly" is too strong.* `seconds` always differs. The set A rows
  (`b053ebca`) were written before `law.TRUTH` moved to quadrature values, so their stored
  `covered` can differ. The readings recompute coverage from `estimate`, `std_error` and the
  current truth, so nothing reads the stored value. A reproduction check should compare
  `estimate`, `std_error` and `ratio_error` only.

**N2. `collect()` would mix code versions silently if a later set covered only part of a label.**
The supersede key is (label, replicate). If set C holds replicates 0 to 399 of a label that set A or
B held at 0 to 799, rows 400 to 799 stay current. That puts two code versions in one reading with no
error. Today every rerun label has exactly the earlier count, so this does not bite. The brief's
completion check also enforces full counts, and the extension draws come later on the new code. A
three-line guard in `collect()` makes it safe for good: refuse when a label in a later set lacks a
replicate that an earlier set holds, and refuse a duplicate (label, replicate, reading) within one
set. Otherwise the logic is sound:

- every reader of `pilot.csv.gz` goes through `load()` (the readings, the design test, and the
  reported cells through `reported_readings`);
- a refusal in a later set correctly supersedes good earlier rows;
- the new test catches marking by label instead of by (label, replicate).

**N3. Re-reading the same seeds after fixes diagnosed on them makes the pilot optimistic.** This is
consistent with the pilot rule, which only keeps pilot streams out of the declared cells, and it
gives a draw-by-draw attribution. But the C grid fix and rule (a) were both diagnosed on these
draws. When reading set C, report the fresh-seed checks beside the in-sample count: C's tail fell
from 6 to 1 on fresh draws, against 8 to 1 on the pilot draws. The predictive pass on rerun labels
is otherwise in-sample for the fix.

**N4. The lower-tail zeroing on G is acceptable, but disclose its maximum, not only its median.**

- On 20 independent draws at 2,000 (`used_side_tails.py`), the rows below the minimum plus 1 (about
  5) have truth 0.114, and rule (a) fits 0.067 against 0.112 with the side open.
- Their share of the squared error has median 0.6% and maximum 12.2%. Overall RMSE is 0.0453
  against 0.0447.
- The implementer's 2% median comes from other seeds and is consistent with this. Its 20,000 line
  rests on 3 draws, although the docstring says 5.
- Heavy tails: on S about 1 row is affected (truth 0.62). The misspecified logistic misses it
  equally with the side open (0.046 against 0.043), so rule (a) adds nothing.
- Law C: 8 rows, share at most 6.3%.

Add the maximum to the rev 3.6 text.

**N5. Data-scientist wording, `estimands.md:477-482`.** "uses an end of the doses it trains on only
where the policy reaches past it, as a shift up does past the smallest dose" is hard to parse. What
falls below the smallest dose is the dose a moved dose came *from*. A clearer version: "Without a
declared range the fit treats the smallest or largest dose it trains on as an edge, but only on the
side where some moved dose would have come from beyond it, as with a shift up and the smallest
dose." It may also help to say that a dose with no limit can declare `Support(-np.inf, np.inf)` to
turn the edge off; a declaration always wins. The lines at 522-524 are correct now.

## Questions asked

**(1) Review-4 findings and the probe table.**

- **Resolved.**
  - B1: `estimands.md:522-525` now states rule (a).
  - B2: implemented.
  - N1: the `PolicySteps` comment is updated, `train` is used, and the W11a helper replicates
    rule (a).
  - N2: Gneg keeps an upper column, so its neutrality check compares two designs.
  - N4: `point-treatment-tmle.md` states `s_k`, `t_j` and the rule.
- **My table under the shipped head** (`table_a.py`, the same seeds as review 4, 10 draws, median
  ratio RMSE with edge-region bias in brackets):

  | case | rule (a) | parent | open | declared | no steps |
  | --- | --- | --- | --- | --- | --- |
  | T, undeclared | 0.1121 (+0.000) | 0.1121 (+0.000) | 0.1520 (+0.238) | 0.1117 (+0.000) | 0.1752 (+0.222) |
  | Exp(1 + W/2), `Shift(0.5)` | 0.0666 (+0.001) | 0.0719 (+0.001) | 3.6771 (+0.517) | 0.0412 | 3.6771 (+0.517) |

  On the W11b held-out maximum, `r_n/r0` is 0.99 to 1.34 on draws 0 to 9.

**(2) Can rule (a) still mislead?**

- **Mostly in the ways measured in N4.** These are a downward pull on the few rows within one shift
  of the active extreme when the support is in fact unbounded.
- **The masks.** The remaining failure modes are the two masks of B1. They are correct in the code
  and need witnesses.
- **Pooling across branches.** At a longitudinal node, the branches of a randomizer share one set
  of sides. I tested a 50/50 up/down randomizer with W11b's moved maximum (`pooled_sides.py`).
  Pooling does not collapse the ratio (`r_n/r0` from 0.45 to 3.31). Per-branch sides and open sides
  both do worse there.
- **Atoms at the edge.** The atom mask is correct and load-bearing (B1).
- **Longitudinal node.** The bounds come from the at-risk training rows. The restored witness and
  its filler-dose control pass and fail as they should.

**(3) Witnesses and mutations.**

- **W11b, held-out maximum.** It passes, and the both-sides mutation zeroes 4 of 5 draws.
- **New exponential witness.** It is real: 0.067 against 3.68, with thresholds 0.25 and 1.0.
- **Gneg bound test and its whole-sample control.** Both are real.
- **Rows-at-risk witness and its filler control.** Both are back.
- **Missing.** The two masks (B1).
- **T-A5 going back to density-only is honest.** Under rule (a), a non-binding declaration replaces
  the observed bound by design, so bit-identity is impossible on the classifier route. The
  docstring says so. A declared support's precedence stays tested through W11d's pricing columns
  and W11a's Bp2 support mutation.

**(4) Brief C.**

- **Labels.** The list is complete and correct. The grid fix moves only `ic_gap_tail_C_n20000`
  (162 draws) and `ic_gap_C_n20000` (draw 25). The implementer's census covered the
  `density`/`dr`/`ic_gap` labels. I extended it to every other label that reads the grid:
  - the boosting, logistic, stacked and learned labels, through `bin_edges`;
  - the cluster flags of `cluster_*` and `ic_gap_*_n20000`, through `isolated_dose_clusters`,
    which calls `_refine`.

  I compared `5b6867c5` (set B's code; `src/` is unchanged between `e3c42ffa` and `5b6867c5`)
  with `ed4be08e`. Over 15,520 draws in 35 labels, 0 change (`grid_moves.py`, sanity-checked on
  draw 25).
- **Classifier labels.** Set A ran the both-sides rule (`e616eb80` is an ancestor of `b053ebca`),
  so the moved set is rule (a) against the parent. That is G, C and S at 2,000, G at 20,000, the G
  and S calibration arms, and `LTMLE`/`SDR`. T and Bp2 declare their support in `fits.support`;
  Gcap is an unmoved extra (N1).
- **`classifier_{C,S}_n20000` really are without steps only.** In `_one`, `with_steps` is
  `(False,)` for n = 20,000 outside `STEPS_AT_LARGE`. `fits.steps(False)` patches
  `policy_module._policy_steps` to `None`, which is the only point-route caller. The committed rows
  have only `without_steps`.
- **Same seeds with supersede.** This is consistent with the pilot rule (see N3).
- **Supersede logic.** Sound, but it can mix versions under partial coverage (N2).
- **CPU-h.** The figures match the committed `seconds` exactly. Per draw this is about 94 s for
  `LTMLE` and 188 s for `SDR`, and C-2 totals 20.0 CPU-h over 3,920 draws. Both wall estimates hold
  at 4 cores: about 7.8 h and 5 h.

**(5) `DoseOnlyRatio`.** See S1. It reads the wrong column, yielding ratio ≡ 1, in every committed
`hazard-mtp` mechanism-wrong classifier cell, and has since it was written. It is not used in any
Fix-9 (`mtp-density-tails`) cell. Fix it before this row regenerates `hazard-mtp`.

**(6) Gaming.** None found.

- The W11a thresholds are unchanged.
- The new witness thresholds sit far from the measured values.
- `STEPS_NEUTRAL_CASES` stays declared unchanged.
- The two failing pilot-design tests are the pending extension and fail the same way on
  `cf1fc429`.
- No margin, cell, threshold, provenance or prose-ledger row was edited.
