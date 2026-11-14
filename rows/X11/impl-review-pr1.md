# X11 PR 1 (parts (j3), (k2)): implementation review

**Verdict: merge after fixes.** No blocker. The code paths are correct and the new tests can tell
when their claims fail. What needs fixing is text the change left stale: two support rows still
tell users that estimated weights refuse, and the renumbering missed one cross-reference.

Counts: blocker 0, major 1, minor 5, nit 3.

Diff reviewed: `git diff 709e220...f234812` on `claude/project-thread-n5dquw`, against plan rev 2
sections 1, 3, 4 and 6 (PR 1 items).

## Verified, no finding

- **Plan conformance (check 1).** Every PR 1 item is built:
  - the `intermediate` field on `LearnedRuleValue` and `OptimalRuleValue`, with validation and a
    definition that names the level;
  - the (j3) refusal replaced by two `INVALID_DECLARATION` refusals;
  - `_point_functional` sets `functional.intermediate` for learned-rule estimands;
  - the learned-rule positivity-at-z branch sits outside the two-arm branch;
  - C6 rewritten;
  - the (k2) refusal removed;
  - the refusal table renumbered in `learned.py` and `point-treatment-tmle.md`;
  - roadmap, delivered page, scope, hard-stop and user-guide edits made.

  Two changes go beyond the plan, and both are needed now that the fit can be reached:
  - The CTMLE/DRTMLE blocker reorder: without it a learned-rule fit at a level would cite the F5
    controlled-direct-effect text.
  - The simulated-confounding refusal (judged below).
- **Method-layer level selection.** `_estimate_point` picks `result_set[functional.intermediate]`.
  Probed: the method layer at z = 0 has the same support key as the engine's level-0 result, and
  both are `supported` under fold evaluation. The default `TMLEMethod()` (stacked report) runs and
  reads `experimental`, as the user guide says. `save`/`load` and `dumps`/`loads` round-trip.
  Refusals on the level fit:
  - the omitted-variable bound refuses with (n2);
  - the placebo refuses with (j4), and so does the default `refute`;
  - `OptimalRuleValue(intermediate=0.0)` refuses with (f3);
  - a rule learner with a level refuses with (j2).
- **Identified record.** For `LearnedRuleValue(intermediate=1.0)` the record holds:
  - consistency `Y = Y(a, 1) when A = a and Z = 1`;
  - no unmeasured confounding of both the treatment and the intermediate;
  - C2 plus `intermediate positivity at Z = 1 ... >= delta > 0 for every arm a`.

  This matches the technical reference ("q_0(z | a, W) bounded away from 0 at every arm"). The
  record without an intermediate has no positivity-at-z sentence and no
  `functional.intermediate`.
- **Blocker reorder (`study.py:5748-5765`).** The level fit gives F27 for `collaborative_tmle`
  and `drtmle`. A controlled direct effect still gives F5, and a plain learned rule still gives
  F27. Correct (but untested; see m3).
- **(k2) on every surface that reads weights**, comparing `weights_estimated=True` with the
  known-weight fit on the same frame:
  - Point, SE and fold rules are identical. The key reads `estimated`, the label `experimental`
    and the inference status `influence_curve`, the same as for a plain `TMLE` with estimated
    weights.
  - The summary carries the same `w, estimated` header and the same weighted-population note as
    a plain `TMLE` with estimated weights. The full conditioning sentence lives in the shared
    `weights_estimated` weight-report note.
  - The omitted-variable bound (fold-evaluated) gives an identical summary.
  - `simulated_confounding` (method layer) gives an identical summary. Its cells pass
    `weights_estimated` through (`simulated_confounding.py:2128`).
  - `refute` placebo gives identical output.
  - Serialization keeps `weight_spec.estimated`.
  - The `loss="blip"` (`LinearRegression`) and `loss="ep"` rule learners with weights give
    identical numbers and read experimental.
  - `ey_optimal_rule` with estimated weights still refuses with the (f3) weights row.
  - `CausalStudy` with `PointTreatment(weights=, weights_estimated=True)` and
    `LearnedRuleValue()` runs, gives the known-weight numbers and reads experimental.
- **Tests (check 3).** Four mutations each made the new tests fail:
  1. Dropping the learned-rule positivity branch fails the identified-record test.
  2. Reverting `_point_functional` to controlled-direct-effect only fails 5 of 8 tests.
  3. Removing `learned_rule_level` from `_FIT_WIDE_RULES` fails the simulated-confounding test.
  4. Always selecting level 0 fails the z = 1 bit-for-bit test and the two-levels-differ test.

  The (k2) test has a nonzero witness: the weighted value is more than 1e-3 from the unweighted
  one. After each mutation the tree was restored and `git status` was clean.
- **Project rules (check 5).**
  - No compatibility code.
  - The numpydoc `name : type` form holds for the new fields.
  - `ruff check` and `ruff format --check` pass.
  - `tests/unit/test_documentation_prose.py`, `test_documentation_links.py`,
    `test_roadmap_layout.py` and `test_documentation_api.py` pass (4,969 tests).
  - `nox -s docs` was not run here.
- **Deviation: simulated confounding of a level.** The refusal is right, and it should not be
  built in this row.
  - Before this change, `identify` refused, so nothing could reach the path. With `identify`
    admitting the fit, the replay crashed with an internal metadata error, so an explicit
    refusal is required (CLAUDE.md: refuse unsupported compositions explicitly).
  - Building the replay needs its own exact witnesses: the anchor cell reproduces the fit with
    frozen level-z rules, the nonzero cells match a manual frozen refit, and the intermediate
    flip is checked. That is the same kind of work as the (j4) placebo, which the plan puts out
    of scope.
  - Widening the existing part (j4) rather than opening a new item follows `guide/science.md`.
  - The refusal is fit-wide and reaches only `parameter_axis == "learned_rule"` with an
    intermediate. The capability reason and the execution refusal quote the same text (probed).
    The documented order test was updated. `point-treatment-tmle.md` and the roadmap record it.

## Findings

### M1 (major): support-row limits still say estimated weights refuse

- **Where:** `src/cleverly/_support_rows.py:734` (`T37.weighted`), `src/cleverly/_support_rows.py:1083` (the
  weighted variant of the T42 stacked row) and
  `docs/technical-reference/method-evidence/learned-rule-compositions.md:228`.
- **What makes it fail:** a learned-rule fit with known weights reads supported, and its estimate
  carries these limits (`support_limits` in `influence.py:1645`). They tell the user "Estimated
  weights refuse.", which is false since (k2): such a fit now runs and reads experimental. The
  evidence page's limitation row says the same thing.
- **Smallest fix:** replace the sentence in all three places with "Estimated weights are not
  measured; such a fit runs under the conditional reading and reads experimental." The
  sibling search found no other copy (`learned-rule-strata.md:381` already says "not
  measured").

### m1 (minor): one stale refusal-table row number

- **Where:** `docs/technical-reference/point-treatment-tmle.md:1988`.
- **What makes it fail:** the known-regimes table says "`repeats` above 1 with `id=`, and
  `strata=` with `id=` | refused, rows 11 and 8". After the renumbering these are rows 10 and 7.
- **Smallest fix:** change it to "rows 10 and 7". The same miss appears in a test docstring:
  `tests/unit/test_learned_rule_refusals.py:287` says "Row 8 holds for the in-sample fit too",
  and should say row 7.
- **Sibling search:** every other reference to rows 7 to 14 under `docs/`, `src/` and `tests/`
  was checked and is correct. The fix also corrected `point-treatment-tmle.md:1563`, which had
  pointed at row 12 (the bootstrap) before the change.

### m2 (minor): reader and scope pages don't mention the analyses a level fit refuses

- **Where:** `docs/user-guide/estimands.md:432-441` and
  `docs/technical-reference/scope-and-refusals.md:102`.
- **What makes it fail:** the user guide now leads a reader to `LearnedRuleValue(intermediate=z)`.
  The paragraphs that follow say that `simulated_confounding` and the placebo run with the fit's
  own rules, and that "the omitted-variable bound runs for this target". For a level fit all
  three refuse: (j4), (j4) and (n2). The scope table lists the placebo of a level but not
  `simulated_confounding` of a level.
- **Smallest fix:**
  - In the user guide, add one sentence after the intermediate paragraph: "With an intermediate
    held at a value, the placebo test, `simulated_confounding` and the omitted-variable bound
    refuse; [Learned rules](...) says why." Link the owning page rather than copying the cases.
  - In the scope row, add "`simulated_confounding` of a level with `intermediate=`" next to "the
    placebo of a level".

### m3 (minor): the CTMLE/DRTMLE blocker reorder has no test

- **Where:** `src/cleverly/study.py:5748-5765`.
- **What makes it fail:** swapping the two branches back (F5 first) makes a learned-rule fit at a
  level cite the controlled-direct-effect text again. No test calls `available_methods()` on
  `LearnedRuleValue(intermediate=z)`. The existing tests cover a plain learned rule
  (`test_learned_rule_refusals.py:802`) and a controlled direct effect
  (`test_adaptive_iptw_refusals.py:154`) only.
- **Smallest fix:** in `TestTheMethodLayerSpelling`, assert that `collaborative_tmle` and
  `drtmle` are unavailable with "F27" in the reason and "controlled direct effect" absent.

### m4 (minor): W-j3a does not check the support key

- **Where:** `tests/unit/test_learned_rule_intermediate.py:735-742`.
- **What makes it fail:** plan W-j3a asks that the method layer equal the engine bit for bit in
  "point, SE, key". The test compares point, SE and fold rules but not
  `result.config.support_key` or the support label. A method-layer path that changed the key
  (for example, by losing the `intermediate` missing axis) would pass. The key matches today
  (probed).
- **Smallest fix:** add `assert method.config.support_key == engine.config.support_key` and
  compare the two support labels.

### m5 (minor): evidence index row not updated

- **Where:** `docs/technical-reference/evidence.md:201`.
- **What makes it fail:** the row describing `tests/unit/test_learned_rule_intermediate.py`
  doesn't mention the new method-layer witnesses (the bit-for-bit level test, the
  two-levels-differ witness, the identified record, the declaration and (j4) refusals). The
  (k2) witness in `test_learned_rule_compositions.py` has no evidence line either.
- **Smallest fix:** add one clause to each row.

### n1 (nit): ambiguous wording about `OptimalRuleValue`

- **Where:** `point-treatment-tmle.md`, intermediate table row "`LearnedRuleValue(intermediate=z)`
  beside ...".
- **What makes it fail:** the row says "`OptimalRuleValue` there refuses with X11 (f3)". In fact
  `OptimalRuleValue()` without a level first meets the "needs the level" declaration refusal.
  Only `OptimalRuleValue(intermediate=z)` reaches (f3).
- **Fix:** write "`OptimalRuleValue(intermediate=z)` refuses with X11 (f3)".

### n2 (nit): identified record's target sentence doesn't name the level

- **Where:** the identified record of a level fit.
- **What:** the record's target sentence still reads "the value of the rule learned on each
  fold's training rows" with no "with Z set to z". The level appears only in the consistency
  sentence, in C6 and in the estimand's `definition`. This is not wrong, but it is easy to miss.
- **Fix (optional):** in `_point_identification`, when `direct and axis == "learned_rule"`, add
  one sentence naming the level.

### n3 (nit): over-long source line and a closed part kept in open work

- `docs/user-guide/estimands.md:386` runs well past the source's line width. Ruff does not wrap
  prose, so this has to be rewrapped by hand.
- `docs/roadmap.md:1064` ("Weights declared estimated ... now run") describes a delivered part
  inside the open-work page. The delivered page already holds it, so this paragraph can shrink to
  one sentence pointing there.
