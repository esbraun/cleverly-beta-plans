# X11 (b2)(1) study design review, repeat: `learned-regimen-ltmle-three-node`

Reviewed: cleverly-tmle `claude/project-thread-kw0z0u` at `8043c543` (`/home/user/cleverly-tmle`),
plan `rows/X11/plan-b2.md` rev 9 sections 5 and 7, `rows/X11/impl-notes-b2.md` and the pilot in
`rows/X11/scripts/b2-pilot/` (plans `2d9f0c2b`), against the Remediation table of
`rows/X11/study-review-b2.md`, `guide/studies.md` (Sizing, Red cells) and `guide/step-prompts.md`
section 7. Scope: whether each remediation answers its finding, and whether the changes brought in
anything new.

**Verdict: run.** Every remediation answers its finding. The coverage count, its pass, the family
product, the new record seeds and the interval readings all reproduce. Neither of the two minor
findings changes a count, a seed or the code. m1 adds sentences to the red-cell reading, which is
part of the declaration, so make that edit before the run. It does not need another review.

Counts: **0 blocker, 0 should-fix, 2 minor, 4 nit.**

## Gated cells at a glance (recomputed at `8043c543`)

The figures come from the design test's own helpers on the pinned `PILOT` readings. The pinned
readings match `readings.py` on the 4,400 rows of `pilot.jsonl`.

| cell | draws | predictive pass | designed chance of a red with no defect |
| --- | --- | --- | --- |
| primary `three_node` | 1,200 | > 0.9999 | < 0.0001 |
| `interval_calibration` | 7,200 | 0.950 (ratio leg 0.951, coverage leg 0.999; both controls > 0.9999) | 0.050, of which 0.048 is high-side |
| `conservative_coverage` | 4,800 | 0.958 (bias 1.000, positive floor 0.958, control ceiling 1.000) | 0.042, almost all on the positive's floor |
| `targeting_necessity` | 1,200 per label | 0.9998 and > 0.9999 | 0.0002 |
| `fold_locality` | 1,200 (2,400 fits) | 0.997 | 0.003 |
| all gated cells | 18,000 fits | **0.907** | 0.093 |

## Minor

### m1. The coverage cell's floor red has no declared ending, and the red-cell reading does not say what a red costs G66

- **Where.** Plan section 5, "Red-cell reading" and "Sizing". Plan section 3.3, which adds G66
  "only if every declared verdict passes".
- **What goes wrong.**
  - S1 moved the coverage cell's binding leg from the control to the positive's coverage floor.
    The pilot reads 0.941 ± 0.005 on 2,000 draws against a floor of 0.92 on the lower end of an
    exact 99% interval. At 4,800 draws the run's coverage must read about 0.929 or more, so a
    true coverage of about 0.93 in this misspecified cell is enough for a red.
  - The designed chance of that red is 0.042. It is now almost as large as the calibration
    cell's high-side chance (0.048). The plan gives that high-side red a full route (m1 of the
    first review), but the coverage red gets only "every other red row is a defect suspect,
    diagnosed before any route".
  - A coverage of 0.93 under a misspecified pseudo-outcome regression is a plausible reading of
    the method itself, not of a code defect. If the diagnosis finds no defect, the declaration
    has no ending for that row, which is the gap m1 closed for calibration.
  - The red-cell reading states only the calibration chance. Section 5 gives the family product
    (0.907), but it does not say what a red means. Under section 3.3, a red in any cell with no
    defect keeps G66 out, the three-node fit stays experimental, and no rerun can cure it
    (guide/studies.md, "Never game": no buying replications). So 0.907 is also the designed
    chance that a correct estimator registers G66.
  - 0.907 is acceptable under the guide. The guide's 0.95 family-wise target applies within a
    calibration family across its arms, and each family here reaches 0.95. Calibration cells
    need at least 0.90, and this one has 0.950. Step-prompts check 4 asks for the chance of at
    least one false red across all gated cells to be computed, not bounded, and it is computed
    (0.093). The product is close to exact. The two cells that carry the risk read disjoint
    pilot arms, so their predictive passes are independent, and the primary and necessity passes
    that share the `three_node` pilot are each above 0.9998.
- **Remediation** (text only, before the run; it changes the declaration's red-cell reading, not
  any count):
  - List each cell's designed red chance in the red-cell reading, using the table above: 0.050
    for calibration (0.048 high-side), 0.042 for coverage (floor), 0.003 for locality, and below
    0.001 for the rest.
  - Declare the coverage floor red's diagnosis: rerun paired arms on fresh seeds, and read the
    per-side misses and the SE ratio against the oracle SE. Declare its no-defect ending in the
    same form as the calibration high-side route: published red under `reporting`, an owner row,
    no green row, and G66's limits not claiming coverage under a misspecified pseudo-outcome
    regression.
  - Next to 0.907, state that a red with no defect leaves G66 unregistered and three-node fits
    experimental, with a designed chance of 0.093. Carry that sentence into the runner brief's
    assessment step.

### m2. The no-clash test omits two X11 studies that the declared seed set covers

- **Where.** `test_learned_regimen_three_node_design.py::_other_x11_seeds`, read by
  `test_no_sample_seed_is_another_x11_studys` and `test_the_first_seed_candidates_were_refused`.
- **What goes wrong.**
  - `_other_x11_seeds` takes the two-node study and `test_learned_rule_optimal_value_design._x11_modules`.
    That list leaves out `learned-rule-optimal-value` itself (18,400 sample seeds) and
    `learned-rule-cvtmle-boundary` (12,000). `learned_rule_run.declared_sample_seeds()` covers
    both: the 30,400 declared seeds that are neither the study's own nor in `_other_x11_seeds`
    are exactly those two studies.
  - Today nothing hides behind the gap. I computed the clashes directly: the declared record
    20271989/90 draws 0 seeds of either study. Of the refused candidates, 20271973 draws 1
    `boundary` seed beyond the 3 the test counts, and every other candidate draws 0 of either.
  - The record therefore stands, and the refused-candidate test stays sound, because it asserts
    lower bounds, which a missing study can only lower.
  - But the no-clash test does not check what its name says. A later edit to either omitted study
    could put one of its seeds on this record without a failure.
- **Remediation.** Add `learned_rule_optimal_value` and `learned_rule_cvtmle_boundary` to
  `_other_x11_seeds`, or build the set from the same module list as
  `learned_rule_run.declared_sample_seeds`. The pinned clash counts still hold as lower bounds.
  This changes no declaration.

## Nits

- **n1.** Plan section 5, "Intervals the cells read", says the two intervals agree for both
  controls at "0.8845 and 0.890 either way". The 0.890 is the 400-draw reading. On 2,000 draws
  `squared_w1`'s control reads 0.8725 on Wald and 0.873 on range-logit, as the Remediation table
  and `impl-notes-b2.md` say.
- **n2.** Plan section 5, "Pilot", says the pilot ran on `aee21388` and that only the 9 refits ran
  on `a663c2e3`. Label 20271966 (1,600 draws) also ran later, and the notes give only
  "`a663c2e3` and later commits". Name the commit label 20271966 ran on. The law and learners are
  unchanged, so this is provenance only.
- **n3.** `readings.py` prints `seconds` 5.14, the mean over every label. The pinned
  `PILOT_SECONDS = 4.27` is label 20271966's mean (4.274), and no script prints it, although the
  `PILOT` comment says the readings come from `readings.py`. Add a per-label seconds reading.
- **n4.** The reason given for m3 ("Rebuilding the shared control would change the two-node
  study's construction too") is overstated. The three-node properties module calls
  `control_row` from its own `_control`, so it could build a range-logit control at SE × 0.80
  without touching the two-node study. Disclosure is still a sound answer, because the readings
  agree (0.8725 against 0.873; 0.8845 both ways) and plan section 7 lists the limits sentence.

## Remediation rows checked

| finding | judgement |
| --- | --- |
| S1 | Answered. `readings.py` gives the pinned `squared_w1` readings (ratio 0.982186, bias −0.04418, coverage 0.941, control 0.8725). The predictive per-cell rule gives 4,800 at 0.9577. 4,400 is the largest count below target, at 0.948. The plug-in pass at 4,800 is 0.9994. The family product is 0.90746. The two halves of the arm agree within noise: 400 draws read coverage 0.9475 and control 0.890, and 1,600 draws read 0.9394 and 0.868. Extending the pilot and resizing before the run is what the guide's Sizing section requires, not buying replications. See m1 for what the new binding leg needs. |
| record seeds | Legitimate. The change is pre-run, it is mechanical (the first pair in steps of two from 20271971 that draws no other X11 study's seed), and it reads no outcome. I recomputed the clash counts of all nine refused candidates (2, 3, 5, 3, 5, 3, 2, 1, 2) and the 0 at 20271989. The next pair, 20271991, would draw 2. 20271989 and 20271990 are no registered record seed, no pilot label, and appear nowhere else in either repository. See m2 for the test's coverage. |
| S2 | Answered. Positives go through `replicate_row`, whose `covered` column reads `reported_inference` (`properties.py:547`). The 1,600 recorded `ci` pairs of label 20271966 match `readings.py`'s range-logit formula to 2.2e-16. The `conservative_coverage` control (`_control` → `control_row`, `critical × SE`) and the `calibration_controls` rows read Wald. `readings.py` reads them that way (`wald=True`, and `np.abs(serr) <= z·0.8·se`). The pins are 0.9605 and 0.941, and the calibration pass is 0.9503. |
| m1 (first review) | Consistent with the Red cells rules. A high-side red excludes 1, so it is correctly a defect suspect. The conservative reading is correctly not declared, because the pilot's 99% interval (about 0.973 to 1.057) contains 1. The no-defect ending publishes red with an owner row and no green row, so it is less favourable than the guide's conservative reading and games nothing. The 0.048 and 0.0006 reproduce from N(1.015, 0.019²) against the 99% half-width of 0.023 at 7,200. The defect branch reruns under a fresh declaration, as the guide requires. |
| m2 (first review) | Answered. The fitted-fold test passes `quad` the integrator's breakpoints. The integrand (`_cell_terms`) evaluates the rules pointwise, so those points only guide subdivision, and a wrong or missing breakpoint in the integrator would still show at 1e-8. |
| m3 (first review) | Disclosure is acceptable (see n4 on the stated reason). Plan section 7 carries the Wald sentence for G66's limits. |
| m4 (first review) | Answered for registration. Plan section 7 lists the warning, the Kish range (25 to 60, as the notes read), the validated interval and the per-side miss rates. |
| n1, n2, n3, n4 (first review) | Answered. Label 20271966 is in `PILOT_LABELS` with 1,600 draws and is checked against the declared seeds. n2's commits are named, but see this review's n2. |
| n5 (first review) | Sound not to adopt. In a positive fit the fallback would need a node-3 stratum of 150 or more training rows with no outcome of one class. The probe draw's smallest minority class is 67 rows, so that is out of reach. In the locality control the fit, the longhand and the truth all use the same fallback. |

## Checks that passed

- **Tests.** `pytest -q -n 4 --dist loadgroup tests/unit/test_learned_regimen_three_node_design.py tests/unit/test_learned_regimen_three_node_harness.py`
  gave 39 passed in 151 s. The two warnings are the expected `SparseInfluenceWarning` (Kish 33
  and 25).
- **Readings.** `readings.py` on `pilot.jsonl` reproduces every value pinned in `PILOT`,
  `PILOT_CONTROLS`, `PILOT_NECESSITY` and `PILOT_LOCALITY`. The rows contain no failed fit, and
  9 rows are refits.
- **Diff scope.** `a663c2e3..8043c543` changes only `SEED`/`RESAMPLING_SEED`,
  `COVERAGE_REPLICATES`, comments, the design test and the harness test. The law, the learners,
  the cells and the verdict rules are untouched.
- **Budget.** 1,200 + 7,200 + 4,800 + 2 × 1,200 + 2 × 1,200 = 18,000 fits on 16,800 distinct
  sample seeds, because the locality cell fits twice per draw. At 4.274 s per fit that is
  21.4 CPU-hours, about 5.3 hours wall on 4 cores. The earlier review's single-process figure of
  4.8 s would give 24 CPU-hours. The first-checkpoint rate check covers either figure.

Probe scripts: `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/r2/`
(`fam.py`, `seeds.py`, `seeds2.py`, `ci.py`). None draws a declared seed or fits a model.

## Remediation (cleverly-tmle `ef8f2ea1`)

| finding | action |
| --- | --- |
| m1 | Done. Plan section 5 lists each cell's designed red chance next to the family's 0.907, declares the `conservative_coverage` red's diagnosis and no-defect ending, and says G66 is not registered while any red row's route is open. The brief states the 0.093. |
| m2 | Done. `_other_x11_seeds` adds `learned-rule-optimal-value` and `learned-rule-cvtmle-boundary`; the record still draws none of their seeds. |
| n1 | Done: 0.8725 (Wald) against 0.873 (range-logit). |
| n2 | Done: label 20271966 ran on `a663c2e3` with uncommitted test-file edits only (committed as `e2d3d54c`). |
| n3 | Done: `readings.py` prints `seconds_by_label`; 20271966 reads 4.274. |
| n4 | Done: the m3 reason in the first review's remediation now says the module could rebuild its own control and keeps the two-node construction by choice. |
