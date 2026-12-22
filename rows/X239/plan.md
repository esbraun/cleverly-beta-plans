# X239 plan: limit composite TMLE support to measured targets
Rev 1, 2026-12-22

Code is cited at cleverly-tmle main `4940e26b` unless a branch is named.

## 0. Sources read

- [scope.md](scope.md) and EFA-056, with `D-new-targets-results.md` (D-017) and its challenge.
- `tests/studies/canonical_composite_drtmle.py`: `TMLE_NAMES`, `fit_cleverly`, `cleverly_rows`. The
  guarded fit scores every target. The `guard=()` fit scores `tmle_ate` and `tmle_ate_mid` only.
- `tests/studies/composite_drtmle_properties.py` (`ordinary_targeting`): the same two contrasts, a regime
  mean and an MSM slope, at n = 2,000.
- `docs/technical-reference/point-treatment-tmle.md:271-292`, the composite TMLE contract.
- The branches this row builds on: X221 (`claude/project-thread-q1n3cw` @ 16e88466), which adds
  `SupportRow.targets`, `MeasuredTarget`, `Target`, `qualify_target` and `Support.row_record`; and X217
  (PR #1259, `audit/x217` @ 7c274e0354b), which passes `estimand=` into `support_for` from
  `stamp_inference` and `_sparse_support`. The two merge without a conflict.
- No paper is needed. The estimator, its influence curve and its conditions do not change.

**The finding on current main** (`pilot/labels.py`, 20 draws a size, oracle nuisances). At the study's
n = 2,000 every estimate now reads experimental, because the smallest effective arm count is about 120
to 144, under the floor of 160 (F44). From n = 3,000 up, all 5 binary and all 9 three-arm estimates
read supported, and so do `ratio()` and `contrast()`. Two of the 14 were ever scored. So the
over-claim is live, and no scored fit of the ordinary estimator lies where the label applies.

**Facts the design uses** (`pilot/why.py`, `pilot/equiv.py`):

- Requesting one target or all of them gives identical estimates and standard errors.
- `ratio()` equals the direct `rr` and `or` bit for bit, interval included. A `contrast()` that rebuilds
  the ATE agrees to 1e-12.
- Changing `reference=` leaves the levels identical. The reversed ratio is the exact inverse, interval
  included.
- Renaming the arms changes nothing beyond solver tolerance (2e-8).

## 1. Scope

**Ships, in one PR:**

1. A point row can declare its measured targets, through X221's mechanism.
2. `D10.tmle_outcome_treatment` and `D10.tmle_three_arm` declare theirs. An estimate of any other target
   is experimental, with a reason that names what was measured.
3. A new Python study, `composite-tmle-targets`, scores every arm functional of the ordinary fit where the
   label applies. The rows declare what it passes.

**Why the study is in this row.** The label must rest on evidence, and the missing evidence costs about 25
CPU-minutes. Relabelling alone would also leave a label that depends on the alphabet: with only `mid vs
high` declared, renaming the arms moves support between two estimates that are equal up to solver
tolerance. Scoring all three pairs removes that. The declarations state only what passed, whatever the
outcome.

**One PR, not two.** The rules hold a library PR until its Python studies pass, and an intermediate
release with the alphabet-dependent label would be worse than either end state.

**Out of scope.** The guarded rows `D10.outcome`, `D10.outcome_treatment` and `D10.three_arm`: their study
scored every arm functional, so their labels stay and their `targets` stay `None`. Their high-arm
statement is X235. An arbitrary `contrast()` on rows without targets is X271. D08 is separate evidence
work. Case-control (X240), derivative C-TMLE (X273), bootstrap (X287) and bands (X288) can declare
`targets` once this lands. Estimates, standard errors and intervals do not change anywhere. No refusal is added.

## 2. Theory

For arm $a$ the fit solves the score of $C_a/g_{c,a}$ and reports $\psi_a$ with curve $D_a$. A difference
reads $D_a - D_b$. The log risk ratio reads $D_a/\psi_a - D_b/\psi_b$, and the log odds ratio
$D_a/\{\psi_a(1-\psi_a)\} - D_b/\{\psi_b(1-\psi_b)\}$. These are delta-method steps, already
shipped. The remainder of each arm is the ordinary product
$E[(g_{c,a}-\hat g_{c,a})(Q_a-\hat Q_a)/\hat g_{c,a}]$. There is no reduced regression, so **the remainder
is not of the linear-remainder form**, and intervals ship under the existing rate condition.

Evidence for one functional does not carry to another. An error common to both arms cancels in the
difference and stays in each level and in both ratios. Two calibrated levels do not calibrate the
difference, because its variance reads their covariance.

A reversed difference flips the sign of the estimate and of the curve. A reversed ratio does the same
on the log scale. Both are the same evidence.

## 3. Code

Base the branch on main once #1260, #1259 and X221's PR A are in. Until then, develop on a merge of both
branches, and open no PR.

1. **Point targets** (`src/cleverly/_support.py`). `Target.visit` and `MeasuredTarget.visits` accept
   `None`, for a point fit. `None` matches only `None`. `MeasuredTarget.covers` accepts a reversed ratio
   as it accepts a reversed difference. X221's existing declarations keep their form.
2. **Names to targets.** A new helper `arm_targets(data, reference_arm)` returns `{reported name: Target}`
   for the arm axis: levels, differences, risk ratios and odds ratios, with arm codes as descriptors. It
   builds each name forward with `arm_alias` and `parameter_name`, as `_ratio_name`
   (`estimators/base.py`) does, and never parses one. `ey1`, `ey0` and `ey[<label>]` are one level.
   ATT, ATC, stratum and other names are absent, so they map to no target.
3. **Where the check runs.** `classify_point_fit` puts that map on a new field
   `Classification.targets`, filled only when the matched row declares targets. `support_for` applies
   `qualify_target` as its last step when the row declares targets, with the `estimand` that X217
   passes. A missing or unknown name has no target and reads experimental, so an unthreaded caller fails
   closed. The interval is `"point"` when the status withholds it, else the interval of the kind. The
   joint kinds `band` and `bootstrap_band` skip this check, because a band's evidence is joint (X288).
   This placement covers the headline, each repeat, `retarget`, both CV reports, and the restamp after a
   score condition (`estimators/tmle.py:1402`), which would erase a check applied once at the end.
   `_sparse_support` (`_arm_leverage.py:787`) keeps `row_record` under the sparse note, as X221's
   `_noted` does.
4. **Derived estimates** (`estimators/base.py`, `contrast` and `ratio`). `ratio()` passes
   `own_target=True` and then checks its own target, on the single-draw and the median paths.
   `contrast()` is experimental on a row that declares targets, since an arbitrary function was never
   scored. This matches X221. The user is told to request the ATE directly.
5. **One mechanism.** Replace X217's `SupportRow.wald_estimands` by `targets` on the two stacked `T53` rows
   (the difference of codes 1 and 0), and delete the field. Labels of shown intervals do not change. A
   withheld interval of a stacked arm mean becomes experimental too, because an error common to both arms
   is a fault of the point estimate. `ratio()` on `T53` is already experimental, since the row licenses no
   `derived`.
6. **The reason.** Extend X221's sentence to points. It names the arms by the fit's own labels, not by
   code: "Row D10.tmle_three_arm measured only the difference between arms mid and high, not this
   estimate." No visit is mentioned. `_summary` already groups this reason kind.
7. **Rows** (`_support_rows.py:2262-2280`). Both rows keep `families=("P1", "P2")`, so a joint request
   still matches the row, and the check acts per estimate. First commit: declare only the measured
   difference of each row, codes (1, 0) and (2, 0). After the study: declare what passed, and add
   `composite-tmle-targets` to `evidence` and its cells to `cells`. Expected end state: binary, both
   levels, the difference and both ratios; three arms, the three levels and every pair's difference and
   ratios. Add a limit that names the nuisances and the law.

## 4. Tests

New module `tests/unit/test_point_measured_targets.py` (add it to its CI tier and to `tests/docs_map.py`).
Fits use the study's laws at n = 4,000, above the floor.

1. **Every reported name**, in both designs, with and without the guard, requested alone and jointly.
   Check label, reason, row, limits and evidence. Before the study commit, only `ate` and
   `ate[mid vs high]` are supported on the ordinary fits. After it, the declared set is.
   Guarded labels equal those of main.
2. **The mechanism, on patched rows**, so that these tests keep their force once the rows declare
   everything. Patch the three-arm row to the single target (2, 0). Then `ate[low vs high]`, every level,
   every ratio, `ratio()` and `contrast()` are experimental, and `ate[mid vs high]` is supported in the
   same result. With `reference="mid"`, `ate[high vs mid]` is supported and `ate[low vs mid]` is not.
   Renaming the labels moves the label with the code.
3. **Paths.** `retarget`, a repeated fit, the restamp after a score condition, a sparse fit (both reasons
   shown, and `ratio()` does not regain support), a withheld status, `summary()`, `to_frame()`, the
   exported table, a plot, the E-value from an ATE, save and load.
4. **Identity.** Estimates, standard errors, intervals and curves equal main's, bit for bit.
5. **Inventory.** Extend `test_measured_target_inventory.py` to point rows that declare targets: a declared
   target needs a gated passing cell on a fit that reaches the row, and every scored target must be
   declared. Pin the point rows that declare (`D10.tmle_*`, `T53.stacked.*`).
6. **Independent arithmetic.** On the exact-law frame, a test-side solver of the armwise score reproduces
   the levels, all differences and both ratios with their curves to 1e-8. A wrong outcome regression
   gives a nonzero update, so a dropped fluctuation fails.
7. **Mutations, each of which must fail a test:** ignore the statistic; ignore the arm pair; compare labels
   instead of codes; accept an unknown name; skip the restamp; skip `ratio()`; let `contrast()` read
   `row_record`; apply the check to a band; drop the reversal; match `None` visits to a longitudinal
   target.

X217's `test_option_outcome_by_arm_witness.py:268,402` pins the old field and sentence. Update both, and
list the edit in the PR.

## 5. Study: `composite-tmle-targets`

**Question.** Are the intervals of every arm functional of the ordinary composite TMLE calibrated where
the label applies?

- **Laws.** The study's two missing-treatment laws, unchanged: `binary_mar_outcome_and_treatment` and
  `three_arm_mar_outcome_and_treatment`.
- **Fit.** `TMLE(cross_fit=False)` through the public API, saturated logistic nuisances estimated on the
  sample (W has three levels, so they are correctly specified). The existing study uses oracle tables;
  estimated nuisances are what a user has. Three arms are fitted at `reference="high"` and `"mid"`, so
  all three pairs are scored.
- **n = 3,000**, just above the floor. In the pilot 97% and 95% of fits read supported there. Every fit is
  scored, whatever its label: conditioning on the label would select draws.
- **Targets.** 17: `ey0`, `ey1`, `ate`, `rr`, `or`; three levels, and three pairs each as a difference, a
  risk ratio and an odds ratio. Ratios are read on the log scale.
- **Primaries.** Truth gate for each target, 2,000 replications a law.
- **Calibration.** `interval_calibration/<law>__<target>__correctly_specified`, R = 6,000 a law on a
  separate seed stream. Bands are the registry's: SE ratio in [0.93, 1.07] and coverage in [0.92, 0.98],
  each by its 99% interval.
- **Controls**, on the calibration draws: a standard error shrunk by 0.70 and added noise, for one level and
  one ratio a law. And the control this row is about, `common_shift`: add one standard deviation to both
  arm levels. The levels must fail and their difference must pass. That shows with numbers why the old
  evidence could not support the levels.
- **Pilot** ([results](pilot/results.txt), 2,400 draws a law and size). At n = 3,000: coverage 0.947 to
  0.956, SE ratio 0.987 to 1.013. At n = 4,000: coverage 0.939 to 0.958, SE ratio 0.980 to 1.013.
- **Pass probability** ([sizing](pilot/sizing.txt)), all 17 calibration cells jointly, by resampling the
  pilot's replicates with their correlation: at R = 6,000 it is 1.00 for a calibrated method and 1.00 at
  the n = 3,000 pilot's own values (0.9975 at the n = 4,000 pilot's). At R = 2,400 it is only 0.69. The design
  test recomputes it with the primaries and the controls included, and must reach 0.90.
- **Comparator.** None. R `drtmle`'s `out$tmle` already agrees with this fit on both scored contrasts, and
  its fluctuation is armwise. Section 4 test 6 checks the levels and ratios independently. An R phase for
  the levels can follow through the local queue and never blocks.
- **Red-cell reading.** `publication_policy="reporting"`. A red target is not declared, so it reads
  experimental, and the cell gets an owner row. No threshold, seed or size moves after the run. A
  control that passes means that the instrument failed: nothing is declared until it is diagnosed.
- **Budget.** About 0.09 CPU-seconds a replicate and law, so about 25 CPU-minutes in all. It runs in a
  run-only session.

The recorded study `composite-missing-drtmle` is not rerun or edited.

## 6. Plots and assessment

No result class, method, engine, family, estimand, option or support-key value is added, so `KINDS`
and the plot matrix do not change. Every plot and every refutation, validation and sensitivity operation
reads the same numbers. Those that show or combine support read the corrected record. The E-value derived
from an ATE retargets a risk ratio, which takes the risk ratio's label (test 3).

## 7. Docs

- `docs/technical-reference/point-treatment-tmle.md`, "A missing treatment": what is measured, and that
  a custom contrast is experimental.
- `method-evidence/observational-missing-data-dr-tmle.md`: say which estimator each scored name belongs to, and
  link the new page. New page `method-evidence/composite-tmle-targets.md`, with its index entry.
- `method-evidence/validation-grid.md` (a TMLE row), `evidence.md:385`, `scope-and-refusals.md:1323`,
  `docs/technical-reference/index.md`.
- `docs/user-guide/reading-output.md` and `data-design.md:322`: a label belongs to one estimate, and two
  estimates of one fit can differ.
- `method-evidence/option-outcome-by-arm.md` only where it quotes X217's sentence.
- `docs/roadmap.md` has no entry for this row.

## 8. Order of work

1. Merge the X221 and X217 branches into the row's branch. Failing tests first.
2. Steps 1 to 6 of section 3, with the two measured differences declared. Push.
3. Declare the study, with its design test. Study design review. Smoke. Brief for a run-only session.
4. Read the study, declare what passed, docs, implementation review, docs review.
5. PR when #1260, #1259 and X221's PR A are in main.

X235 edits neighbouring lines of the D10 rows. Whichever lands second merges.

## 9. Open questions

None blocks. Two judgements for the reviewer:

- **Guarded rows stay undeclared.** With `reference="mid"` a guarded fit reports the pair `low vs mid`, which
  its study did not score. Recommended: leave it. Every functional was scored there, the fit does not
  depend on arm names, and declaring by code would make its label depend on the alphabet.
- **Folding X217's field into `targets`.** Recommended: yes, since five open rows will need the same check.
