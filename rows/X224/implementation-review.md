**Verdict: fix then ready.**

# X224 implementation review

Commit reviewed: cleverly-tmle `87803499` against `4940e26b`, with plan rev 2 and `scope.md`.

Findings: **0 blockers, 1 major, 1 minor, 0 nits.** The code is right. The major finding is a red
documentation gate.

## Checks

| check | result |
| --- | --- |
| 1. Diff against plan and acceptance | Every item of plan sections 3, 4 and 7 is present, and nothing is extra. No finding, apart from finding 1 on the documentation gate |
| 2. Numbers | No finding. Check A: 39 fits, 885 estimates with their intervals, and every influence curve are identical to `4940e26b` |
| 2. Labels, reasons, evidence, `derives` | No finding. The only label changes are the three groups the plan lists, all `supported` to `experimental`, on cross-fitted fits with `g_bounds="auto"`. The reasons read as true sentences |
| 3. Routes | No finding. Fit, `ratio()`, `contrast()` and `ratio_contrast` are in check A, for every ordered block pair. Labels, reasons and `ratio()` are the same after `dumps` and `loads`. `CausalStudy` with `scale="ratio"` is tested with and without $Z$. `summary()` ran on every fit and reads the estimates' own labels. A ratio of two effects refuses, before and after |
| 4. Tests | Finding 2. Of 12 new mutations, 9 fail a test. The 3 that survive change a reason and no label. No threshold is loosened. The fixture edits add keyword arguments whose defaults keep the old fits |
| 5. Registry rule | No finding. A law's `has_z`, its outcome type and its calibration labels give the table. The wrong entries `natural/True/binary` and a no-$Z$ `ratio` scale each fail it. The rule that S0 licenses both functionals rests on a bit-for-bit equality test. All 49 rows `*__correctly_specified` behind the labels read `pass` on the two evidence pages. `mediation_registry` was already in the `once` tier, and `test_test_tiers.py` passes |
| 6. Statements in the docs | No finding on truth. No missed statement in `docs/`, `README.md` or `src/`. The release notes for 0.2.10 stay true |
| 6. Generated docs | No finding. The edit to `mediation-effects.md` is at line 563, outside the generated blocks (lines 97 to 448). No text of that row occurs in `tests/` or `src/`. `tests.docs_impact --base 4940e26b` prints `PASS` |
| 6. Prose gate | Finding 1 |
| Nuisance standard | No finding. No label reads a learner, and the reasons keep the condition on the fit's own learners |

## Findings

### 1. Major: the prose gate fails

The edits make two paragraphs of eight sentences, and the ledger `tests/prose-report.md` judges
neither. The fast tier fails.

```
$ .venv/bin/python -m pytest -q -p no:cacheprovider tests/unit/test_documentation_prose.py
AssertionError: 2 finding(s) with no recorded judgment.
  docs/technical-reference/mediation.md:386  paragraph-length  8 sentences: Without $Z$, the ...
  docs/user-guide/mediation.md:168  paragraph-length  8 sentences: Each estimate carries a ...
1 failed, 24 passed in 8.09s
```

At `4940e26b`, `python -m tests.prose --path` reports no unjudged finding on either page.

Fix: split each paragraph, not the ledger. In the user guide, start a new paragraph at "An
in-sample fit". In the technical reference, start one at "A quantity derived from the estimates".
Then run the test again. Rerun `python -m tests.prose --update` only if line references in the
ledger move.

### 2. Minor: no test reads the functional or the outcome in some reasons

Three mutations of `src/cleverly/estimators/mediation.py` pass all 158 tests of
`test_mediation_refusals.py`, `test_mediation_registry.py`, `test_mediation_result.py` and
`test_support_reason_text.py`:

| mutation | what a user then reads |
| --- | --- |
| `ratio()` passes `"binary"` in place of `_outcome_type(self.data)` | with $Z$ and a continuous outcome, the generic no-row reason with evidence `()`. Without $Z$, a reason that says "binary outcome" |
| `ratio()` passes `"interventional"` in place of `self.functional` | a natural ratio's reason says "interventional". An incremental block ratio with $Z$ gives the generic reason |
| `_result` inverts `confounder` for the incremental functional | an incremental fit of a continuous outcome names the wrong design |

No label is wrong in any of them, because `derives` holds. The plan gives the reason text as the
only sign of a wrong argument in `ratio()`, and the acceptance criteria ask for aligned reasons.

Fix: in `test_derived_estimates_read_experimental_where_no_study_measures_them` or beside it, check
the `ratio()` reason of the continuous fit with $Z$ ("interventional mediation effects of a
continuous outcome on the ratio scale with a mediator-outcome confounder") and evidence `("X5",)`.
In the `natural`/`rr` case of `test_a_ratio_helper_agrees_with_the_result`, use the full phrase
"natural mediation effects of a binary outcome on the ratio scale without". Add one incremental fit
of a continuous outcome with $Z$ that reads "with a mediator-outcome confounder".

## Commands and output

All mutation and comparison runs used `git archive` copies under `/tmp/x224-impl`, since deleted,
with `PYTHONPATH` set to the copy. `cleverly.__file__` was printed for each version.

**A. Old against new.** The grid is functional x confounder x outcome x scale x (cross-fitted auto,
in-sample auto, cross-fitted `g_bounds=0.2`), with the 400-row sweep frame, two folds and
`random_state=0`. Equality is exact (`repr` of estimate, SE and interval; `np.array_equal` of each
curve).

```
fits 39 err 33 estimates compared 885
CHANGED interventional, no Z, binary, difference, cross-fitted, auto: ratio(), ratio_contrast
CHANGED interventional, no Z, binary, ratio, cross-fitted, auto: ide_rr, iie_rr, ite_rr, ratio(), ratio_contrast
CHANGED interventional, no Z, continuous, difference, cross-fitted, auto: all blocks and effects
```

The 33 errors are refusals (natural with $Z$; a ratio scale for a continuous outcome or an
incremental fit), with the same type and message prefix in both versions.

**B. Mutations** (the four modules above, 158 tests):

```
ratio reads binary always                     158 passed
ratio hardcodes interventional                158 passed
_result confounder inverted for incremental   158 passed
ratio uses natural functional                 3 failed
_result binary always                         2 failed
_result confounder True for continuous only   1 failed
_result confounder True for blocks scale      7 failed
drop first reason                             9 failed
design text inverted                          22 failed
add natural/True/binary                       2 failed
no-Z interventional ratio in the table        7 failed
effects read scale difference                 5 failed
```

**C. Targeted tests at `87803499`:** the four modules, 158 passed. `test_documentation_links`,
`test_roadmap_layout`, `test_docs_map`, `test_incremental_tilt_range_support`,
`test_truncation_label`, `test_mediation_incremental` and `tests/e2e/test_mediation`, 7893 passed.
`test_test_tiers`, 3 passed. The `mediation.py` doctest, 1 passed. Ruff check, ruff format and mypy
on `mediation.py`, clean.

**Not completed:** `test_method_evidence.py -k mediation` reached its 100-second limit with no
verdict. The surviving mutations were not run to completion against `test_mediation_incremental.py`
and `tests/e2e/test_mediation.py`; the first reads only the theorem name and the tilt sentence of a reason (lines 358 and 487), and
the second reads no reason. The three mutations the
author ran were not repeated.

## Remediation (9b66fb21)

| finding | adopted | change |
| --- | --- | --- |
| 1 | yes | both paragraphs split where the review says; the prose gate passes |
| 2 | yes | the natural, continuous and incremental ratios check the reason, and the first two the evidence; a continuous incremental fit is tested with and without Z. Each of the three mutations now fails `test_mediation_result.py` |
