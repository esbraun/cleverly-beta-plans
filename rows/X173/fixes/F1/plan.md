# X173-F1 fix plan

Finding: [X173-F1](../../../../external-review/library-audit-2026-12-06/findings/X173-F1.md).
F2, the band fields that nothing validates, folds into the same change. Written against tmle main `78e72bda`
in the implementation phase. Status: under Opus-medium plan review.

## Problem

`refute()` gives `simulated_outcome`, `dummy_outcome` and `plasmode` rung `L2` (a pass or fail) once the
draw count reaches the caller's `EquivalenceBands.minimum_draws` (`refute.py:4745`). This happens under
any bands. The registry rows they resolve against carry no replicate or band scope. As a result:

- `minimum_draws=10` makes a fail certain.
- Loose bands make a pass certain.

The guide's promises are "fewer [than 400] print the numbers with no pass or fail" and the
one-in-fifteen false-fail rate. Both hold only at 400 or more draws on the default bands.

`reassignment` gets this right. It withholds the verdict below the bands' minimum (default 400)
and off the pilot bands (`_reassignment_test.py:361-390`). Its registry scope is
`replicates={400}`.

## Decision: one verdict rule for all four tests, and `minimum_draws` removed

The chosen option is the one the stub left open. It replaces both stub options A and B, and
mirrors `reassignment`.

1. **Remove `EquivalenceBands.minimum_draws`.** CLAUDE.md keeps no compatibility. The field
   only ever let a caller move the calibration point of the shipped bands, and no calibration
   backs that move. The calibrated minimum becomes the constant `DEFAULT_BAND_REPLICATES` (400,
   `_readings.py:39`).
2. **A verdict needs both the default bands and at least 400 draws.** In the generated-outcome
   branch (`refute.py:4745`), `calibrated` becomes `len(values) >= DEFAULT_BAND_REPLICATES and
   _calibrated_bands(bands)`. `_calibrated_bands` is a new helper in `_readings.py`. It returns
   true when `(bias, se_ratio, coverage)` equal those of `EquivalenceBands()`, and
   `_reassignment_test.py` uses the same helper in place of its `pilot_bands` comparison
   (`PILOT_BANDS` is `EquivalenceBands()`).
   - User bands still compute and print their readings, with the user's band in each
     `detail`. They then carry no verdict, at rung `L1`, with the sentence "These bands differ
     from the calibrated ones (bias 0.20, standard-error ratio 0.85 to 1.15, coverage 0.88 to
     0.99), so the readings state no verdict."
   - Why not "bands no looser than the defaults": at 400 draws, stricter bands give
     near-certain fails. For example, bias 0.05 against an interval half-width of about 0.098.
   - Why not refuse non-default bands: the guide documents `outcome_bands=` as a way to read
     the numbers against other bands. A descriptive reading keeps that use and makes no claim.
   - Draws at 400 or more stay licensed for the generated tests, as today and as the guide says
     ("a pass or fail at 400 draws or more"). `reassignment` keeps its registry scope of exactly
     400. F4 documents that.
3. **`_reassignment_test.py`.** `calibrated` reads `DEFAULT_BAND_REPLICATES`, and the
   `why` text names 400 from that constant. `_reassignment.py:1200` loses its
   `bands.minimum_draws` mention.
4. **The guard says what it checks.** The `_refuse_generated_rule` docstring
   (`refute.py:2105-2111`) changes to "Refuse a subclass of EquivalenceBands; other band values
   are read with no verdict." Its message stays the same.
5. **F2, validation of band fields.** `EquivalenceBands.__post_init__` rejects bad values with
   `ValueError`, before any refit:
   - `bias` that is not a finite real number greater than 0;
   - `se_ratio` or `coverage` that is not a 2-tuple of finite reals with low < high;
   - `se_ratio` low ≤ 0;
   - `coverage` outside [0, 1].

   The rules accept `int`, `float` and numpy reals, and reject `bool` and `str`. This turns the
   `coverage="ab"` TypeError that F2 saw after 400 refits into an up-front error.

## Callers to update (no compatibility shims)

- Tests that used `EquivalenceBands(minimum_draws=10)` to reach the verdict path cheaply will
  instead monkeypatch the threshold constant in the module that reads it. That module is
  `refute.py` for the generated tests and `_reassignment_test.py` for reassignment, so both
  import `DEFAULT_BAND_REPLICATES` by name. The affected tests are:
  - `test_generated_outcome_refutation.py:967`
  - `summary_fixtures/checks.py:191`
  - `test_reassignment.py:867`, the `verdicts` fixture, which already patches registry rows to
    R = 10
- `tutorial_semantics/discharge_to_readmission.py:500` asserts `DEFAULT_BAND_REPLICATES == 400`.
- `tests/studies/learner_assessment_reassignment.py:760` changes to `bands = BANDS`.
  - This edit is result-neutral. Below 400 draws, the reassignment registry scope
    (`replicates={400}`) already leaves every reading unlicensed. The `why` is "no calibration
    covers this fit" both before and after, and no number moves.
  - It is declared in `tests/canonical/provenance-revisions.md`.
- Docs:
  - UG `refutation.md` l. 215-217 says other bands print their numbers with no pass or fail.
  - TR `validation-methods.md` l. 5359 changes to "the calibrated minimum is the same 400, and
    only the default bands carry a verdict".
  - The `EquivalenceBands` docstring is updated.

## Witnesses and controls

- **p06 cases.** `min10-*` and `min2-10-sim` now fail at construction, because the field is
  gone. A replacement witness covers the 10-draw case: a 10-draw default-band run gives `L1`
  with no verdict.
- **Loose and strict bands.** Each case runs at 400 draws with `band_readings` monkeypatched
  to inside or outside, so no 400 refits run. The bands are `EquivalenceBands(bias=50,
  se_ratio=(0.01, 100), coverage=(0, 1))` (loose) and `EquivalenceBands(bias=0.05)` (strict).
  Each gives `passed is None` and rung `L1`, has the bands sentence, and prints the user's band
  in `detail`. This covers all three generated tests.
- **Positive control.** Default bands at 400 draws, with the same monkeypatch, give `L2` and a
  verdict. The test patches the threshold to 10, so it stays cheap. A second test asserts the
  unpatched constant is 400.
- **Mutation control.** Drop the `_calibrated_bands` term, or go back to reading a
  caller-supplied threshold, and the loose-band witness passes (it should fail). Run once by
  hand and record the result in the PR body.
- **Reassignment.** Existing tests keep their meaning. A new case gives off-default bands at
  the patched threshold no verdict, which is the existing pilot-band path now going through
  the shared helper.
- **F2.** One parametrised test covers each bad field value: `"ab"`, `(1,)`, `(0.9, nan)`,
  `True`, `-1`, `(0, 1.2)` for coverage, and `(0, 1)` for se_ratio. The default
  `EquivalenceBands()` and one valid custom set still construct.

## No study rerun

The change withholds verdicts and moves no registered number:

- Registered studies run at 400 draws on the default bands.
- The reassignment study line is result-neutral, as above.

## Plan review (Opus medium, 12-09) and remediation

The review found two majors and four minors. It approved the plan once the majors were addressed. All six are folded in:

1. **Major: bands branch strings.** The `calibrated` check splits into `enough_draws` and `default_bands`.
   - Off-default bands get their own text. The sentence is the bands sentence above. `evidence` reads "Its bands differ from the calibrated ones, so it gives no pass or fail." `withheld` reads "its bands differ from the calibrated ones".
   - All of these go in `resolved`.
   - When both conditions apply, the too-few-draws text wins, because more draws are the first thing to fix. The bands sentence is also appended.
   - Witnesses assert `evidence` and `withheld`.
2. **Major: mutation control.** An automated test is parametrised over one-field changes: bias, se_ratio low, se_ratio high, coverage low and coverage high.
   - Each change must give `_calibrated_bands(...) is False` and no verdict at the patched threshold.
   - The control works like this: if the helper compares only one field, the test fails. The hand-run mutation is recorded in the PR body.
3. **Minor: normalising fields.** `__post_init__` takes any length-2 real sequence and normalises each field to a `float` or a `tuple[float, float]` with `object.__setattr__`. A list of the default values then compares equal.
4. **Minor: rejecting bools.** `bool` is rejected before the `numbers.Real` check. The parametrised bad values name the field each one targets.
5. **Minor: refusal messages.** Both messages are reworded, `refute.py:2110` and `_reassignment.py:1189-1193`: "a subclass of EquivalenceBands is refused; other band values are read with no verdict".
6. **Minor: release note.** The release notes get an entry for the removed `EquivalenceBands.minimum_draws`.

On callers, `learner_assessment_reassignment.py` drops the unused `replace` import if nothing else uses it. Tests patch the threshold in `refute` and `_reassignment_test`, and never in `_readings`.
