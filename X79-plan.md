# X79 plan: a repeat_stability control that can fail on its own

- Row: TRACKER 25b, roadmap id X79 (filed 2026-10-21 by the X46 thread, plans #307).
- Repo base: cleverly-tmle main fb4461a8. Branch `claude/project-thread-2pccj4` in both repos.
- Thread: "Repeat-stability control rows" (cmsg_01SGEzGjUnRawkmyRzYxJfL9TKjnNPyMAoYCdPQtbbELuV).

## 1. The defect

Two registered studies carry a `repeat_stability` family, and both have the same flaw.

| study | module | cells today | what the control publishes |
| --- | --- | --- | --- |
| `repeated-crossfit-tmle` (point) | `tests/studies/repeated_crossfit_properties.py` | `three_repeats` (positive), `one_repeat_control` (control) | the pair's ratio SD(median)/SD(draw 0) = 0.635 and the pair's `passed` |
| `longitudinal-repeated-crossfit` | `tests/studies/longitudinal_repeated_crossfit_properties.py` | five labels x (`__three_repeats` positive, `__one_repeat_control` control) | the pair's ratio, 0.66 to 0.70, and the pair's `passed` |

The "control" is the denominator arm of the positive comparison. It writes the positive row's
interval and verdict, so it cannot fail unless the positive fails. Its description ("the spread
ratio of the first draw against itself stays under the declared boundary") names no comparison.
CLAUDE.md asks for a control that fails when the component it guards is wrong. Here the guarded
component is the repeat layer's variance reduction, and the rule is `U < 1` on the paired spread
ratio. The control must therefore be a comparison where no reduction exists and the rule must
refuse to read one.

The TRACKER row names only the longitudinal study. The point study has the identical scaffolding
("fix the pattern, not the instance", AGENT-BRIEF), so this row fixes both.

## 2. Design

### 2.1 Options considered

| option | ratio under the truth | can it fail by chance or by defect? | cost | verdict |
| --- | --- | --- | --- | --- |
| A. Independent single draw: SD(draw 1)/SD(draw 0) on the same fixed sample, paired by trial | exactly 1 (draws 0 and 1 are i.i.d. fold draws given the sample; learners are deterministic, `random_state = 0` in the longitudinal fits) | yes: a downward-biased ratio or bootstrap, or draws that are not exchangeable, make it read `U < 1` and fail | none extra in the longitudinal study (draw 1 is already fitted inside the three-draw fit); one cheap `repeats=1` refit per trial in the point study | **chosen** |
| B. Deliberate mutation: the "median" replaced by draw 0 | exactly 1 with a zero-width interval `[1, 1]` | only deterministically; it measures no sampling noise and tests nothing about the bootstrap's size | none | rejected as the control; it is a degenerate witness. A unit test keeps it (2.6) |
| C. A three-draw fit whose draws all reuse one split | exactly 1, zero width | as B | one extra fit | rejected, as B |

Option A is the best statistical control. Under it the rule's null holds exactly, so the control
checks the size of the `U < 1` rule on the study's own fold-seed law, with non-normal estimate
distributions, at the study's own 400 trials. Its expected verdict is the negation of the
positive rule.

### 2.2 Cells

Mirror the `repeat_increment` precedent in the same module (`h3__repeat_median` positive,
`h3__single_draw` positive as the base arm, `h3__inflated_se_control` control with the reversed
rule, one shared `property_passed`).

| cell (longitudinal: `<label>__` prefix) | role | replicate rows hold | summary row publishes | `passed` |
| --- | --- | --- | --- | --- |
| `three_repeats` | positive | the three-draw median of the trial | ratio SD(three_repeats)/SD(one_repeat), its 99% paired-bootstrap interval, the boundary, the one-draw spread share | `U < 1` and share above `STABILITY_SPREAD_FLOOR` (longitudinal); `U < 1` (point) |
| `one_repeat` (renamed from `one_repeat_control`) | positive | the `repeats=1` fit at the first derived seed (identical to draw 0, checked per trial as today) | the same pair as `three_repeats`: it is the base arm of that ratio | the pair's verdict |
| `second_draw_control` (new) | control | draw 1 of the trial's three-draw fit (longitudinal: `repeated.repeats[1].estimates[name]`; point: a `repeats=1` fit at `plan.seeds()[1]`, checked against `repeated.repeats[1].psi["ate"]`) | ratio SD(second_draw_control)/SD(one_repeat), its interval, the boundary, the share | `U >= 1` and share above the floor (longitudinal); `U >= 1` (point) |

`property_passed` on the three gated rows of a label = positive verdict and control verdict.

The renaming from `one_repeat_control` to `one_repeat` is required: a row named "control" with
role positive would mislead a reader. No compatibility alias (CLAUDE.md).

Why draw 1 rather than a fresh `repeats=1` fit in the longitudinal study: `LongitudinalRepeat`
documents that draw `r` equals a `repeats=1` fit at `random_state=seed`, and the per-trial
draw-0 identity check already exercises that equality. Draw 1 is free; a refit at n = 80,000
would add a third of the stability cost. In the point study the refit costs milliseconds, and
`RepeatFit` holds only `psi` and `DrawInference`, so the refit gives a full estimate object for
`replicate_row`. Add the equality check against `repeated.repeats[1].psi["ate"]`.

Bootstrap seeds: the positive keeps its stream (`repeat_stability`, `bootstrap`[, label]). The
control uses its own stream (`repeat_stability`, `bootstrap`, `second_draw`[, label]), so its
interval is not resampled with the positive's index matrix.

### 2.3 Rules (both studies)

- Summary: `stability_verdicts` (longitudinal) and `_summarize_repeat_stability` (point) compute
  both ratios, write each pair's columns onto its own rows, and set `passed` and
  `property_passed` as in 2.2. Population-sampling columns stay blank on all three rows (#374).
- Failure accounting (`PROPERTY_RULES`): two clauses per family.
  - Positive clause: as today, applying to cells `three_repeats` and `one_repeat`, reading cells
    (`three_repeats`, `one_repeat`). Adverse completion raises the ratio.
  - Control clause: applies to `second_draw_control`, reads (`second_draw_control`,
    `one_repeat`). Adverse completion lowers the ratio: numerator's lost estimates at the
    survivor mean, denominator's at each vertex split; judged `U >= 1` (a new
    `property_failures.at_or_above_judge` for an upper endpoint, or a local judge, matching
    `ceiling_judge`'s naming; the longitudinal share clause reads the one-repeat arm at SE max
    as today).
  - Point study: `spread_ratio_clause(side="lower", judge=<U >= 1>, cells=("second_draw_control",
    "one_repeat"))`. Check that `side="lower"` places fills as intended for an upper-endpoint
    judge; if the helper ties `side` to the endpoint it reads, add the needed parameter rather
    than mis-place the fills.
- `cells_of`, `_role`, `declared_cells`, `PROPERTY_CELLS`, `repeat_stability_cells`,
  `STABILITY_CELLS`, `CONFIGURATION["repeat_stability"]["control"]` updated for three cells.

### 2.4 Pass probabilities and red-cell reading (longitudinal declaration)

- Control per label: at a true ratio of exactly 1 the 99% two-sided interval's upper endpoint is
  at or above 1 with probability about `Phi(z_0.995) = 0.995`. Declare
  `repeat_stability/<label>__second_draw_control: 0.99` in `PASS_PROBABILITIES`, computed in
  `test_longitudinal_repeated_crossfit_design.py` beside the positive's (the declaration table
  gains a `repeat_stability control` rule; `declared_key` maps it).
- Design test, empirical: resample the pilot's one-draw arm (`stability.csv.gz`, column `one`,
  120 trials per name) into two independent arms of 400 and read the control rule on a small
  number of repetitions with the study's bootstrap; assert the observed control pass rate is
  consistent with >= 0.97. Keep it within the fast tier's budget (fewer bootstrap replicates are
  allowed for this check only, stated in the test), or drop it if it cannot be made cheap and
  rely on the analytic value. Reviewer to judge.
- Family: five controls, correlated through the D fits; joint pass >= 1 - 5 x 0.005 = 0.975.
  Combined with the positives (1.00) the stability family passes jointly with >= 0.97.
- `RED_CELL_POLICY` rule 7 gains: "A red `second_draw_control` row (its upper endpoint below 1)
  is a defect suspect in the ratio, the bootstrap or the draw seeds, never an owner row. Its
  chance probability is about 0.005 per label." Rule 10 already covers a control that does not
  fail where declared.
- Point study: no pass-probability table exists. State the 0.995 control probability in the
  module docstring and the evidence page.

### 2.5 Descriptions and docs

- `tests/studies/evidence/descriptions.py`: replace the two stability descriptions in both
  places. `one_repeat`: "the first draw alone on the same fixed sample; the base of the pair's
  spread ratio" / "the pair's verdict: the spread of the median over this spread stays under the
  declared boundary". `second_draw_control`: "the second draw of the same three-draw fit, alone"
  / "the spread of an independent single draw over the first draw's spread must not fall below
  the declared boundary (no reduction exists to read)".
- Method-evidence pages `docs/technical-reference/method-evidence/repeated-cross-fitting.md` and
  `repeated-cross-fitted-longitudinal.md`: regenerated tables, and prose that names what each
  stability row compares and states the measured control ratios. STE rules, prose ledger
  (`python -m tests.prose`, `--update`, judge findings).
- Study READMEs (`tests/canonical/repeated_crossfit/README.md`,
  `tests/canonical/longitudinal_repeated_crossfit/README.md`): the stability paragraph and the
  rerun section.
- `docs/roadmap.md`: X79 is not listed there; no change. TRACKER row 25b closed on merge.

### 2.6 Tests

- Update `tests/unit/test_method_evidence.py` (the `repeat_stability` block near line 1286):
  per role, positive rows read `U < bound`, control rows read `U >= bound`, the three rows of a
  label share `property_passed`, and the control's ratio differs from the positive's (a
  regression witness for this defect: the control must not publish the positive's interval).
- `tests/unit/test_longitudinal_repeated_crossfit_study.py`: update
  `test_a_stability_label_at_rounding_spread_is_red` for three cells; add a nonzero witness: a
  synthetic set where draw 1 has the median's spread (ratio 0.5) turns the control red while the
  positive stays green; and one where draw 1 has draw 0's spread keeps both green.
- Deliberate-mutation unit test (option B as a witness): rows where the "median" equals draw 0
  give a positive red (`U = 1`, not `< 1`).
- Point study unit tests (`tests/unit/test_repeated_crossfit.py` and any property test): the same
  three-cell checks; the `second_draw_control` refit equals `repeats[1].psi["ate"]`.
- `tests/unit/test_property_failures.py` if the new judge is shared.
- Fast suite, ruff, mypy, prose, `nox -s docs`.

## 3. Studies to regenerate (cloud; local queue paused 2026-10-21)

| study | what reruns | how | budget (cloud, 4 vCPU) |
| --- | --- | --- | --- |
| `repeated-crossfit-tmle` | whole declared run (it has no inherit path); only `repeat_stability` rows may change beyond float noise | `python -m tests.canonical.repeated_crossfit.regenerate --jobs 4 --output <scratch>` | measured before the run; expected under 2 CPU-hours |
| `longitudinal-repeated-crossfit` | `stability_d`, `stability_i` and the primary phase; every other fit set inherited | `inherit.py` updated: `FITTED` = the two stability sets, `REDRAWN` -> `REFITTED = ("repeat_stability",)`; then `part.py --part stability_i`, `--part stability_d`, then `regenerate.py --jobs 4` | probe in 3.1; primary ~2 CPU-hours |

- Every other property row of the longitudinal study must equal the committed one bit for bit
  (`inherit --check <baseline>`); primary rows to rtol 1e-12, atol 1e-14 (as #374).
- Point study: compare every non-stability row of the new `properties.csv` with the committed
  one; differences above rtol 1e-12 are a defect suspect, and the PR body reports the maximum.
- Provenance: record the rerun in `tests/canonical/provenance-revisions.md` only where a gated
  hash or an inherited row needs it (inherited rows: yes, as #374 did).
- Runs use local-disk checkpoints under `/home/claude/x79-runs` (`LOCALAPPDATA`), a tracked
  background task, and a 35-minute check-in. `/mnt/project-files` is full; nothing goes there.
- Pre-run Opus-medium design review (project rule) before the declared runs.
- Red-cell reading declared in 2.4 before the run.

### 3.1 Cost probe

One longitudinal stability trial per law timed in the cloud before the run (result recorded in
`X79-progress.md`). 400 trials per law.

## 4. Out of scope

- No estimator code changes. The positive rule, boundary, trial counts and sample seeds stay.
- `ltmle_repeated`, `sdr_repeated`, `ipsi_repeated` have no `repeat_stability` family (checked
  by grep for `paired_spread_ratio_interval` and `MAX_REPEAT_SPREAD_RATIO`).

## 5. Plan review remediation (X79-plan-review.md, all 11 findings accepted)

| finding | change to the plan |
| --- | --- |
| 1 | Stability fits use the per-trial base seed, not `random_state = 0`; the exact null still holds (seeds by `SeedSequence`, deterministic learners). Longitudinal reads `repeats[1]` without refit. |
| 2 | `PASS_PROBABILITIES["repeat_stability/<label>__second_draw_control"] = 0.99`, computed in `declaration()` as an analytic row (`repeat_stability control`). Joint bound for the five controls >= 0.95; rule 11 states the stability family's joint probability. |
| 3 | Per-trial refusal in both studies when draw 1's fold assignment equals draw 0's. Point refit at `seeds()[1]` checked against `repeats[1].psi["ate"]`. |
| 4 | Control rows publish both endpoints; rule 7 adds: a control with L > 1 is a seed or exchangeability defect suspect, reported, not gated. |
| 5 | Longitudinal `_stability_rule` uses `group="label"` with `PROPERTY_GROUPS["repeat_stability"]` (three cells per label); point rule `group="family"`. Update `docs/development/method-benchmarking.md` line for `repeat_stability`. |
| 6 | Longitudinal: three clauses. Positive ratio clause (cells three_repeats, one_repeat), control ratio clause (second_draw_control), share clause on all three rows (one_repeat at mean, SE at max). |
| 7 | New shared judge `upper_at_or_above_judge` in `property_failures.py`, unit witness; fix `spread_ratio_clause` `side` docstring (direction of the fills). |
| 8 | Also update: point docstrings and `CONFIGURATION` seed streams; `test_repeated_crossfit.py:335` test name; longitudinal docstring table; `document.py` boundary direction for the control; `test_method_evidence.py` stability block grouped by label; `claims.py` unchanged (same margin). |
| 9 | `inherit.py`: `FITTED` adds `stability_d`, `stability_i`; `--check` compares `three_repeats` and `one_repeat` (old name `one_repeat_control` mapped) at rtol 1e-12, atol 1e-14 with identical verdicts, excludes only `second_draw_control`. New X79 section in `provenance-revisions.md`. |
| 10 | Point study: full declared rerun, no reuse. Declared drift reading: discrete columns and verdicts exact, floats within 1e-9, maximum reported, beyond 1e-9 a defect suspect. Positive stability rows compared as in 9. Check the targeted-composite test on the plain manifest. |
| 11 | Empirical design-test check dropped. |
