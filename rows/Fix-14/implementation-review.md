# Fix-14 implementation review

Verdict: **needs another review**. The doc claims and the missing axes need code and text
changes, so a second pass should check them.

Scope:
- cleverly-tmle `git diff origin/main...origin/claude/project-thread-1i60xq` (PR #648, commit
  `86ebf497`): `tests/unit/test_sweep_coverage.py`, `docs/development/contributing.md` and
  `docs/development/testing-strategy.md`.
- Plans main `0a8242f` (`176f14e`): `guide/step-prompts.md` sections 1, 2, 4 and 5, and
  `guide/process.md`.

Counts: blocker 0, major 4, minor 6, nit 2.

## Verified, no finding

- The test passes and is cheap: `pytest -q tests/unit/test_sweep_coverage.py --durations=3` gives
  `5.68s call ... 7 passed in 5.81s`.
- The test fails when a kind goes missing. Removing every `iptw*` kind and running `swept()` on the
  rest reports `engine:adaptive_iptw`, `family:P5` and `method:point/adaptive_iptw`
  (`/tmp/claude-0/fix14/ctl.py`, control C1).
- The `UNSWEPT` seed is exactly the measured gap set: 5 methods, 10 engines, 12 families and 7
  estimands (`probe.py`). The owner `Fix-15` exists as TRACKER row 68, and that row names "the
  `UNSWEPT` map of Fix-14".
- The pin works in both directions: the stale-entry and outlived-entry controls fail as designed.
- `covered()` does not crash on a result without a config or a support key. It returns the method
  alone (C3: `frozenset({'method:point/tmle'})`; C3b with `config=None`:
  `frozenset({'method:effect_modification/ep'})`). The engines, families and estimands it leaves
  out then show as uncovered, which is the fail-safe direction. A result with no `assessment_family`
  or `fitted_method` raises `AttributeError`, which is a loud failure and acceptable.
  `AdaptiveTMLEResult` and `StructuralNestedMeanResult` declare both as ClassVars
  (`atmle_result.py:345-347`, `structural.py:2176-2178`).
- Prose: `python -m tests.prose` reports no unjudged finding on the touched pages, and
  `pytest tests/unit -k prose` gives `33 passed`.
- Template numbering: nothing in `guide/` refers to the old plan sections 6, 7 or 8, or to the old
  review checks 7 or 8. The command was `grep -n -i "section [6-9]|check [6-9]|plan section|..."`
  over `guide/*.md`, `README.md` and `TRACKER.md` at `0a8242f`. It found only the template's own
  lines and unrelated audit text. Older rows' reviews cite their own plan's numbering, which is
  history and stays.
- `process.md` step 2 and the step-prompts section 1 item 6, section 2 check 7 and section 5 check 7
  agree with one another.

## Findings

### 1. Major: the docs describe a plot matrix that does not exist on main

- **Where:** `contributing.md:205` (table row `FAMILIES and EXPECTED in
  tests/unit/test_plotting_result_matrix.py`), `contributing.md:214-215` ("The plot matrix fails
  when a plot has no entry for a result family"), and the new `testing-strategy.md:56` bullet.
- **State:** `ls tests/unit/test_plotting_result_matrix.py` gives "No such file". Fix-13 has no
  plan yet. If PR #648 merges first, main documents a check that does not run. The step 4 verify
  line ("tests/unit/test_sweep_coverage.py and the plot result matrix") cannot be run either.
- **Fix:** hold PR #648 until Fix-13 merges. Otherwise drop the plot-matrix row and sentences now,
  and let Fix-13 add its own row, which plan section 7 already allows.

### 2. Major: the refusal wording contradicts `test_refusal_codes`

- **Where:** `contributing.md:209-211` ("refused with a `Refusal` that states the reason and a
  roadmap id"), step-prompts section 1 item 6 and section 2 check 7.
- **State:** `tests/unit/test_refusal_codes.py` (`GAP_CODES`, `roadmap_code_findings`) fails a
  literal roadmap id beside any code other than `IMPLEMENTATION_GAP` or `INFERENCE_GAP`.
- **Fix:** reword as "a roadmap id when its code is a gap code". In `contributing.md`, also allow
  "not applicable, with the reason", matching the template's "unchanged ... (say why)".

### 3. Major: the plan's fifth axis is not built, and nothing records why

- **Where:** plan rev 1.1 adds result families in Fix-13's `FAMILIES` as a fifth axis. The test has
  four, and its docstring only points to the matrix.
- **State:** a new result family can merge with no plot-matrix entry, and Fix-14's coverage test
  stays green.
- **Fix:** add the axis when Fix-13 lands, keyed as in plan-review finding 5. Or record the
  deferral explicitly in the plan, with owner Fix-14 and the trigger "Fix-13 merged". Do not close
  the row before then.

### 4. Major: the universes miss whole result classes and the option axes

- **Where:** `test_sweep_coverage.py::universe`.
- **State:** `ContinuousSurvivalResult` (`study.py:6627`), `DoseResponseResult` and
  `VariableImportanceResult` declare no assessment family, so no axis sees them. The
  `missing`, `splitting` and `dependence` key values that no kind fits are invisible: 7 values,
  including a plain cross-fitted fit and repeated cross-fitting (plan-review findings 1 and 2).
  The new testing-strategy bullet ("coverage of every estimator") and the docstring ("Every
  estimator the library ships") claim more than the test checks.
- **Fix:** add the `result:` and marginal option axes, seeding the gaps to X101 and Fix-15. Until
  then, narrow both claims to "every fitted method, engine, target family and registered point
  estimand that a capability row or support row declares".

### 5. Minor: the controls never exercise `covered()` or `universe()`

- **Where:** `test_sweep_coverage.py:_CONTROLS`.
- **State:** "a kind is removed" subtracts two strings from the swept set, and "a new engine
  appears" adds a string to the universe. Neither touches the readers. Patching
  `cleverly.assessment.ASSESSMENT_CAPABILITIES` does not reach `universe()` (C2: `False`), because
  the name is bound at import.
- **Fix:** replace the first control with C1, `swept()` over a real subset of `KINDS`. Make the
  second patch the module-level names in `test_sweep_coverage` with a synthetic capability row and
  a synthetic support row.

### 6. Minor: elements covered outside the universe are ignored

- **Where:** `gaps()`.
- **State:** `TMLEResult.fitted_method` defaults to `"unknown"` (`base.py:589`). A kind built that
  way, or a new method or engine that a kind fits but no declaration names, passes silently.
- **Fix:** add `sorted(fitted - elements)` as an "undeclared" finding. The set is empty today.

### 7. Minor: `Exemption` checks only that the fields are not blank

- **Where:** `test_every_exemption_names_a_reason_and_an_owner`.
- **State:** an owner is free text, and all 34 entries share one generic reason.
- **Fix:** validate the owner pattern, and check a roadmap heading for X, F and P ids
  (plan-review finding 3). Section 5 check 7 should list the added keys from
  `git diff origin/main -- tests/unit/test_sweep_coverage.py`.

### 8. Minor: the testing-strategy list is punctuated inconsistently

- **Where:** `testing-strategy.md:55-56`.
- **State:** the old last item ends "executable examples.", and the new item follows it with no
  `;` chain.
- **Fix:** end the old item with `;`, and the new one with `.`.

### 9. Minor: "that test's `UNSWEPT`" reads as the plot matrix's test

- **Where:** `contributing.md:215-216`.
- **State:** the sentence just before it is about the plot matrix.
- **Fix:** write "`UNSWEPT` in `tests/unit/test_sweep_coverage.py`".

### 10. Minor: "template section 6" is ambiguous

- **Where:** `process.md` step 2.
- **State:** `step-prompts.md` has its own "## 6. Review remediation".
- **Fix:** write "plan section 6 of step-prompts.md section 1".

### 11. Nit

The step 4 `<verify>` line in `step-prompts.md` runs to about 150 columns. Rewrap it to the file's
100-column width.

### 12. Nit

The PR keeps `UNSWEPT` in the test module, where the plan places it in
`_capability_sweep_support.py`. Keep the PR's placement and update the plan.

## Round 2

Reviewed: cleverly-tmle PR #648 head `cb9bb875`, and plans PR #620 (`6576611`), which carries
plan rev 2 and the template wording.

Verdict: **merge after fixes**. No blocker or major finding is left. Five minor findings and one
nit remain, and none of them needs another review.

### What was run

| check | command | result |
| --- | --- | --- |
| coverage test | `PYTHONPATH=.:src pytest -q tests/unit/test_sweep_coverage.py --durations=3`, in a worktree at `cb9bb875` | `10 passed in 5.58s` (`5.35s` is the main test) |
| lint and format | `ruff check` and `ruff format --check` on the test and `docs/development` | `All checks passed!`, `22 files already formatted` |
| prose | `pytest -q tests/unit/test_documentation_prose.py` | `25 passed` |
| mypy | `mypy tests/unit/test_sweep_coverage.py` | 4 errors, all in support modules the test imports (`_simulated_confounding_support.py:338` and `_known_mechanism_support.py`). `mypy tests/unit/test_capability_row_sweep.py` reports the same 4 at `origin/main`, so the PR did not add them |
| result-class universe | `rc.py` | 13 public `...Result` classes, 5 of them pinned as assessment outputs. No public class outside the `...Result` names carries `assessment_family`, `estimates` or `fitted_method` |

### The round 1 majors

| round 1 finding | status |
| --- | --- |
| 1: the docs describe a plot matrix that does not exist | resolved. `contributing.md` and `testing-strategy.md` no longer name it, and plan rev 2 item 5 moves it to a follow-up PR after Fix-13 |
| 2: the roadmap-id wording contradicts `test_refusal_codes` | resolved in `contributing.md` and in step-prompts section 1 item 6 and section 2 check 7 |
| 3: the fifth axis is not built and nothing records why | resolved as an explicit deferral (plan rev 2 item 5) |
| 4: the universes miss result classes and option axes | resolved. There is a `result:` axis (`ContinuousSurvivalResult` owned by X101, five classes by Fix-15) and per-value axes for `outcome`, `missing`, `treatment`, `weighting`, `splitting` and `dependence` (10 gaps seeded to Fix-15) |

The round 1 minors on controls and undeclared methods are adopted. A live control rebuilds the
coverage from `KINDS` without the IPTW kinds. A fitted method that no capability row declares now
fails (`test_a_method_no_row_declares_fails`). Each owner must match
`(X|F|P|R)\d+|Fix-\d+`. The template numbering stays consistent.

### Remaining findings

1. **Minor: `result_classes()` finds classes by name only.** A new fit result class whose name
   does not end in `Result` (an `...Fit` or `...Curve`) escapes the axis. Nothing escapes today
   (`rc.py`), so this is a convention risk. Fix: add one docstring sentence stating the rule, or
   also count any public class that declares `assessment_family` or `fitted_method`.
2. **Minor: section 5 check 7 does not list the added exemptions.** Plan rev 2 item 3 says "the
   template's review checks list every added element", but section 5 check 7 in step-prompts is
   unchanged. Fix: add "List each `UNSWEPT` key added in
   `git diff origin/main -- tests/unit/test_sweep_coverage.py`, and confirm that its owner's
   `TRACKER.md` row names the gap."
3. **Minor: the templates name a plot-matrix file that does not exist yet.** Step-prompts section 1
   item 6, the step 4 verify line and section 5 check 7 all name
   `tests/unit/test_plotting_result_matrix.py`. Fix: add "(once Fix-13 has merged)".
4. **Minor: the deferred plot axis has no trigger outside the plan.** Fix: note in Fix-14's
   progress or TRACKER row that the row stays open until the plot-axis PR merges.
5. **Minor (carried from round 1): `process.md` still says "template section 6".** That number
   is ambiguous next to step-prompts' "## 6. Review remediation".
6. **Nit (carried from round 1): the step 4 verify line is still unwrapped.**
