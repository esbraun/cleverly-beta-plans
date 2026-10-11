# RM37 implementation plan: refusal texts that misstate their reason

Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm37` (branch `agent/beta-rm37`,
at origin/main `8ec68865`). Use its own venv: `.venv/Scripts/python.exe` (verified:
`cleverly.__file__` resolves under the worktree).

Revision 2: remediated against `RM37-plan-review.md`. Every finding and decision is adopted; see
"Review disposition" at the end. No open question remains.

## 1. Scope

Roadmap row (remediation 0.1, tier e): "correct the longitudinal continuous-dose refusal, its two
labels, and the missing-treatment entry". Details section `#rm37-refusal-texts-that-misstate-their-reason`
(`docs/roadmap.md:240-264`):

> Three texts state a reason that the code or the sources contradict. No number moves, and each
> refusal stays in place. Only its text changes.

Work items quoted from the roadmap:

1. "Rewrite the `shifts` refusal. Name the categorical nodes that the fit accepts, state that a
   continuous dose needs an intervention density at every node, and cite X12."
2. "Move the continuous-dose row to 'not written yet' on both pages, with the Theorem 3 locator
   and a link to X12. The scope page joins it with stochastic categorical policies in one row, so
   split that row. Keep the stochastic categorical policy under its current label until X18
   part (c) decides it."
3. "Replace the `treatment_delta=` row with the behavior that ships. Link X18 part (b)."

Acceptance: "a refusal test pins the new `shifts` text, and the two pages agree with the refusal
taxonomy. `python -m tests.prose` reports no unjudged finding." Plus the general Definition of done
(`docs/roadmap.md:190-204`), and the brief's rule that a delivered row leaves `docs/roadmap.md`
with every cross-reference fixed.

Tier e by extension covers "an argument check or a capability row that misstates what a call
accepts or needs". Sibling texts making the same false claim are **in scope** (decided): the
module docstring, two `longitudinal/data.py` messages, the dataset helper message, the "Seventeen"
count, and the ledger kinds of `incremental`, `delta` and `interventions`. None moves a number.
The review's sweep (finding 11) confirmed no further sibling exists.

## 2. Findings

### 2.1 The `shifts` refusal (required)

`src/cleverly/longitudinal/estimator.py:203-206`, in `_REFUSED`:

```python
"shifts": (
    "a shift moves a continuous dose, and a longitudinal fit takes a binary "
    "treatment at every node"
),
```

False: `LTMLE` takes categorical nodes (`src/cleverly/longitudinal/data.py:1020-1067`, up to
`MAX_TREATMENT_LEVELS = 20`). Raised by `refuse_unsupported` (`estimator.py:341-350`) as
`TypeError(f"{name}= is not supported by a longitudinal fit: {reason}")`, at construction
(`:1929`, `:1957`) and at `fit` with `where="LTMLE.fit"` (`:2105`).

Replacement (final):

```python
"shifts": (
    "a modified treatment policy on a continuous dose is not written yet for a "
    "longitudinal fit. LTMLE takes binary and categorical nodes, and a regimen "
    "assigns one label per unit at each node. A shift needs a conditional density of "
    "the dose at every node, and each node's intervention density ratio enters the "
    "cumulative product. Díaz, Williams, Hoffman and Schenck (2023), Theorem 3, "
    "covers that target. docs/roadmap.md X12 tracks it"
),
```

Must contain "continuous dose" (`tests/e2e/test_ltmle.py:994`), "categorical", and
"docs/roadmap.md X12 tracks it". Non-ASCII "í" is already used in src messages
(`estimators/drtmle.py:1175`).

Tests:

| file:line | current | change |
| --- | --- | --- |
| `tests/unit/test_refusals.py:150` | `Row("shifts", "a different question", ...)` | `Row("shifts", "not written yet", ...)` |
| `tests/unit/test_refusals.py:238-242` | floor comment quotes the old `shifts` text, "94 characters" | rewrite **last** (after the `incremental` suffix lands): name the keyword with the shortest non-redirect reason and its length, computed from `_REFUSED` (expected `n_bootstrap`, 163, per review finding 6). Do not quote the text |
| `tests/e2e/test_ltmle.py:994` | `("shifts", "continuous dose")` | unchanged |

New tests in `tests/unit/test_refusals.py`:

- `test_the_shift_refusal_names_the_nodes_ltmle_takes_and_x12`: `LTMLE({"always": 1, "never": 0}, shifts=1)`
  raises `TypeError`; assert the message contains `"categorical"`, `"continuous dose"`,
  `"Theorem 3"`, `"X12"`, and does **not** contain `"binary treatment at every node"`. The negative
  assertion is the nonzero witness for the text change: it fails on the current text (review
  finding 5 confirmed).
- `test_ltmle_fits_the_third_label_of_a_categorical_node` (witness for the message's
  "categorical nodes" claim). Reuse fixtures, add no frame builder:
  `from tests.unit.test_sequential_design import multivalue_panel` and
  `from tests.unit.test_pooled_longitudinal_targeting import _linear_settings`.
  Fit `LTMLE({"third": (2, 0), "never": 0}, **_linear_settings(reference="never")).fit(frame,
  outcome="Y", treatment=("A1", "A2"), baseline=("W1",), time_varying=((), ("L2",)),
  censoring=("C1", "C2"))` on `multivalue_panel(n=600, seed=8)` at `n_folds=1` (the settings'
  default; assert it). Assert on the fitted object:
  1. the first node carries three levels: read `result.diagnostics.support().to_frame()`,
     row `("third", 1)` of `assigned_shares`, and assert it lists three `label=share` entries
     with the third label at share 1 (the pattern `tests/e2e/test_ltmle_multivalue.py:80-104`
     reads); and
  2. the `"third"` regimen mean is finite.
  Deliberate mutation for the proof: collapse label 2 into label 1 in the frame
  (`frame.loc[frame["A1"] == 2, "A1"] = 1`). The witness must fail (the level-count assertion,
  or the fit's "no unit followed" refusal). Record which in the PR.

### 2.2 The continuous-dose rows on two pages (required)

**`docs/technical-reference/longitudinal-tmle.md:308`** (`## Variations`, table at 302-315).

Current: `| a **continuous dose** at a node | a different question | there is no label to assign, so the intervention is a shift along a conditional density at every node. A numeric node with coarse support is accepted, and warns that its values became unordered arms |`

Replacement, moved among the `not written yet` rows after line 313:
`| a **continuous dose** at a node, and `shifts=` | not written yet | Díaz, Williams, Hoffman and Schenck (2023), Theorem 3, journal page 853, covers a fixed modified treatment policy $d(a_t, h_t)$ on a continuous dose. The fit needs a conditional density of the dose at every node, and each node's density ratio enters the cumulative product. `LTMLE` estimates no such density, so it refuses `shifts=` by name. It reads a numeric node as unordered arms. It warns at 10 or more distinct values, and it raises `DataError` above 20. [X12](../roadmap.md#x12-modified-treatment-policies-beyond-the-additive-point-shift) part (b) holds the work |`

New row (pairs with the `incremental` ledger move), among the `not written yet` rows:
`| `incremental=` | not written yet | Kennedy (2019), *Journal of the American Statistical Association* 114(526), treats incremental interventions on a time-varying treatment. The tilt is built from the mechanism, so it needs the product of tilted mechanisms and a mechanism submodel at every node. [X19](../roadmap.md#x19-incremental-interventions-over-time) holds the work |`

Stochastic row (line 307) keeps `a different question`; append
"[X18](../roadmap.md#x18-natural-extension-reviews) part (c) reviews it."

Intro at `longitudinal-tmle.md:298-300`. Current: "Seventeen point-treatment keywords are refused
**by name** on a longitudinal design, each with its own reason. The list is in `_REFUSED` in
[...]. The refusals that are statements about the *question* rather than about coverage are these."
(`_REFUSED` has 12 keys.) Replacement:
"`LTMLE` refuses each point-treatment keyword in `_REFUSED` in [`longitudinal/estimator.py`](...)
by name, with its own reason. Some keywords redirect to the argument that does the work.
`interventions=` redirects to `regimens=`. The table gives the refusals that are statements about
the question, the construction, or coverage." No count and no completeness claim.

**`docs/technical-reference/scope-and-refusals.md:399`** (multi-valued table).

Current: `| stochastic categorical policies and continuous doses at a longitudinal node | a different question | both change the intervention *density* rather than which label is assigned, so neither is the parameter the sequential regression identifies |`

Split into:
- `| stochastic categorical policies at a longitudinal node | a different question | a policy that assigns a distribution changes the intervention *density* rather than which label is assigned, so it is not the parameter that the sequential regression identifies. [X18](../roadmap.md#x18-natural-extension-reviews) part (c) reviews it |`
- `| a continuous dose at a longitudinal node | not written yet | Díaz, Williams, Hoffman and Schenck (2023), Theorem 3, journal page 853, covers a fixed modified treatment policy $d(a_t, h_t)$ on a continuous dose. `LTMLE` estimates no conditional density of the dose at a node, and it refuses `shifts=` by name. [X12](../roadmap.md#x12-modified-treatment-policies-beyond-the-additive-point-shift) part (b) holds the work |`

Counts on the same page (drop the number, decided):
- line 85 "Which multi-arm surfaces are covered, and which five are not" -> "which are not".
- line 388 "The informative entries are the five that do not." -> "The informative entries are those that do not."
- after lines 402-405, add: "The continuous-dose row needs no new source. It needs the implementation that X12 part (b) holds."

`### Not written yet` table (`scope-and-refusals.md:38-60`), add two rows:
- `| `shifts=` on `LTMLE`, and a continuous dose at a longitudinal node | [longitudinal TMLE](longitudinal-tmle.md#variations). Díaz, Williams, Hoffman and Schenck (2023), Theorem 3, covers the target. `LTMLE` raises `TypeError` by name at construction or at `fit`. [X12](../roadmap.md#x12-modified-treatment-policies-beyond-the-additive-point-shift) reopens it |`
- `| `incremental=` on `LTMLE` | [longitudinal TMLE](longitudinal-tmle.md#variations). Kennedy (2019) treats time-varying treatments. `LTMLE` raises `TypeError` by name at construction or at `fit`. [X19](../roadmap.md#x19-incremental-interventions-over-time) reopens it |`

Line 48 (DRTMLE not-written-yet row) lists "missing treatment"; append
"[X18](../roadmap.md#x18-natural-extension-reviews) part (b) reviews a missing treatment."

### 2.3 The missing-treatment row (required)

`docs/technical-reference/dr-tmle/supported-estimands.md:139`:
`| missing treatment (`treatment_delta=`) | reserved for a future published construction. ... |`
`treatment_delta` exists nowhere in src or tests. Probe (worktree venv):

| column | exception | raised at | message |
| --- | --- | --- | --- |
| numeric with NaN | `DataError` | `src/cleverly/data/validate.py:158` | "A contains missing or non-finite values" |
| object/category with None or NaN | `DataError` | `src/cleverly/data/causal_data.py:1199-1202` | "treatment column 'A' contains missing values and is not numeric. ..." |

Replacement row:
`| a missing treatment value | no keyword declares a missing treatment. The data container raises `DataError` before any learner: `src/cleverly/data/validate.py` for a numeric column, and `src/cleverly/data/causal_data.py` for any other column. [X18](../../roadmap.md#x18-natural-extension-reviews) part (b) reviews the indicator reduction to $\Delta_A \cdot \Delta_Y \cdot 1\{A = a\}$ |`

Section intro (`supported-estimands.md:125-127`). Current first sentences: "Each because the
derivation read here does not cover it, not because the loop would not run. Every row raises at
construction or at `fit`, with a message naming what a derivation would need. The
`weights_estimated=` row is the one exception." Replacement:
"Each row below is refused because the derivation read here does not cover it, or because no code
path accepts the input. A refused row raises at construction or at `fit`. Its message names what a
derivation would need. The missing-treatment row raises `DataError` from the data container, and
its message asks for complete data. The `weights_estimated=` row does not raise." Then keep the
existing sentences about the `"estimated_weight_plugin"` status unchanged.

New test in `tests/unit/test_drtmle_missing.py` (imports `NeverFit`, `never_fit_learners` already):

- `test_a_missing_treatment_value_is_refused_before_any_learner`. Build a fresh 100-row frame
  `{W1, A, Y}` with binary `A` and binary `Y` (seeded rng); do **not** use `_binary_trial`.
  Parametrize:
  - float column, `A[3] = np.nan`, match `"missing or non-finite"`;
  - object column (`"t"`/`"c"` labels), `A[3] = None`, match `"contains missing values and is not numeric"`.
  Set `NeverFit.calls = 0` before each case. Fit
  `DRTMLE(cross_fit=False, estimands=("ate",), simultaneous=False, **never_fit_learners(),
  reduced_outcome_learner=NeverFit(), reduced_treatment_learner=NeverFit())` with
  `outcome="Y", treatment="A", covariates=["W1"]`. Assert `DataError` with the case's match and
  `NeverFit.calls == 0`. (`never_fit_learners()` is already passed to `DRTMLE` at
  `test_drtmle_missing.py:449`; it resets `calls`.)
- Control, same parametrization on the clean frame: the fit raises `NeverFit`'s `AssertionError`
  and `NeverFit.calls > 0`. This proves the missing value causes the refusal.

### 2.4 Sibling texts (in scope)

| file:line | current text | replacement |
| --- | --- | --- |
| `src/cleverly/longitudinal/estimator.py:46-49` (module docstring) | "... over a binary treatment at every node" | "... over a binary or categorical treatment at every node" |
| `src/cleverly/longitudinal/estimator.py` `_REFUSED["incremental"]` | "a tilt of the mechanism is built out of g, so over time it needs the product of tilted mechanisms and a mechanism submodel at every node" | append ". docs/roadmap.md X19 tracks it" (the e2e match "tilted mechanisms" survives) |
| `src/cleverly/longitudinal/data.py:1011-1016` (`_TOO_MANY_LEVELS_REMEDY`) | "... A continuous longitudinal dose is a different estimand -- the intervention is a shift of a conditional density at every node rather than an assigned label -- and LTMLE does not estimate it." | "Collapse the levels into the arms you actually want to report. A continuous longitudinal dose needs a modified treatment policy, with a conditional density of the dose at every node, and LTMLE does not estimate it yet (docs/roadmap.md X12)." |
| `src/cleverly/longitudinal/data.py:1057-1064` (`DataWarning`) | "... a continuous longitudinal dose is a different estimand and LTMLE does not estimate it." | "... LTMLE does not yet estimate a modified treatment policy on a continuous longitudinal dose (docs/roadmap.md X12)." |
| `tests/unit/test_longitudinal_data.py:546` | `assert "different estimand" in str(raised.value)` | `assert "X12" in ...` and `assert "modified treatment policy" in ...` |
| `src/cleverly/datasets/longitudinal.py:268-269` (`_check_step_rule`) | "a longitudinal fit takes a binary treatment at every node, so d_2 must return 0 or 1" | "this law's treatment is binary at every node, so d_2 must return 0 or 1" |
| `tests/unit/test_refusals.py:152` `incremental` | `"a different question"` | `"not written yet"` (paired with the new page rows in 2.2) |
| `tests/unit/test_refusals.py:153` `delta` | `"a different question"` | `"wrong by construction"`, matching `longitudinal-tmle.md:312` |
| `tests/unit/test_refusals.py:149` `interventions` | `"a different question"` | `Row("interventions", REDIRECTION, ..., instead="regimens=")`; `test_a_redirection_says_where_to_go_instead` then checks it |

`test_every_kind_is_one_the_documentation_defines` accepts `"not written yet"` and
`"wrong by construction"`. No code comment or docstring may name RM37 (commit `eea70774`).

## 3. Theory and eligibility notes

- Continuous dose under `LTMLE`: the target is published (Díaz, Williams, Hoffman and Schenck
  2023, Theorem 3, p. 853; `docs/references.md:612`), so its kind is "not written yet". Support
  needs a per-node dose density, its ratio in the cumulative product, `g_bounds` on the product,
  exact-law witnesses, mutation controls and two studies against `lmtp` 1.5.4. That is X12
  part (b), main roadmap 1.3, not this PR.
- Stochastic categorical policies stay `a different question` until X18 part (c) decides.
- Missing treatment: X18 part (b) reviews the indicator reduction; this PR documents the shipped
  `DataError` only.
- Longitudinal `incremental=`: published (Kennedy 2019, time-varying); X19 holds the work. This PR
  changes its kind and text pointer only.

## 4. Ordered task checklist

Setup
- [ ] `cd C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm37`; `git status` clean;
      `.venv/Scripts/python.exe -c "import cleverly; print(cleverly.__file__)"` under the worktree.

Code (text only)
- [ ] Rewrite `_REFUSED["shifts"]` (2.1).
- [ ] Append "docs/roadmap.md X19 tracks it" to `_REFUSED["incremental"]` (2.4).
- [ ] Fix the module docstring at `estimator.py:46-49`.
- [ ] Rewrite `_TOO_MANY_LEVELS_REMEDY` and the `DataWarning` text in `src/cleverly/longitudinal/data.py`.
- [ ] Rewrite the `_check_step_rule` message in `src/cleverly/datasets/longitudinal.py:268-269`.

Tests
- [ ] `tests/unit/test_refusals.py` ledger: `shifts` and `incremental` -> `"not written yet"`;
      `delta` -> `"wrong by construction"`; `interventions` -> `REDIRECTION, instead="regimens="`.
- [ ] Add `test_the_shift_refusal_names_the_nodes_ltmle_takes_and_x12` (2.1).
- [ ] Add `test_ltmle_fits_the_third_label_of_a_categorical_node` reusing `multivalue_panel` and
      `_linear_settings` (2.1).
- [ ] `tests/unit/test_longitudinal_data.py:546`: replace the assertion (2.4).
- [ ] `tests/unit/test_drtmle_missing.py`: add the missing-treatment test with its control (2.3).
- [ ] Rewrite the floor comment at `test_refusals.py:238-242` now (after the `incremental`
      suffix): compute the shortest non-redirect reason from `_REFUSED`, name the keyword and length.
- [ ] Mutation proofs, one process, hash-verified backup of each mutated file first:
      (a) restore the old `shifts` text: the shift-text test fails;
      (b) remove `A[3] = ...` from the missing-treatment case: the refusal test fails, the control passes;
      (c) collapse label 2 into 1 in the categorical witness frame: the witness fails.
      Restore every file and verify its hash. Record the three outcomes in the PR description.
- [ ] `pytest tests/e2e/test_ltmle.py -k RefusesByName` confirms "continuous dose" and
      "tilted mechanisms" still match.

Docs (STE: one idea per sentence, <= 25 words in descriptions, no em dash or `--`)
- [ ] `longitudinal-tmle.md`: rewrite the intro at 298-300; move and rewrite the continuous-dose
      row; add the `incremental=` row; append the X18(c) link to the stochastic row (2.2).
- [ ] `scope-and-refusals.md`: split line 399; drop the counts at 85 and 388; add the sentence
      after 402-405; add the two `### Not written yet` rows; append the X18(b) link at line 48.
- [ ] `dr-tmle/supported-estimands.md`: replace the row at 139; rewrite the intro at 125-127 (2.3).

Roadmap (`docs/roadmap.md`)
- [ ] Delete the RM37 row at line 35. Leave RM36 at priority 0.2.
- [ ] Line 48 tier e: `RM37` -> `no open row`.
- [ ] Line 74 (X12 dependency): drop "; RM37".
- [ ] Delete `### RM37. ...` (lines 240-264, up to `### RM36`).
- [ ] Line 385: "an update of the RM37 refusal texts, which then point to the shipped fit." ->
      "an update of the `shifts` refusal in `_REFUSED`, and of the continuous-dose rows of the
      longitudinal and scope pages, which then point to the shipped fit."
- [ ] Line 343 (X18 part (b), "refusal today"): after "(`src/cleverly/data/validate.py`)" add
      "or (`src/cleverly/data/causal_data.py`) for a non-numeric column".
- [ ] Do not edit lines 17-19 (the `4ce96cda` record pointer stays true for RM8 to RM33).
- [ ] `grep -rn "RM37\|rm37" docs src tests README.md` over text files returns nothing.

Prose ledger
- [ ] `python -m tests.prose`; review every finding on the four touched pages; rewrite where possible.
- [ ] `python -m tests.prose --update`; write `accepted: <reason>` for each retained row in
      `tests/prose-report.md` (no existing rows for these pages).

Full checks and handoff
- [ ] `ruff format .` and `ruff check .` over the whole tree.
- [ ] `mypy` as configured in `pyproject.toml`.
- [ ] `pytest -q -n auto --dist loadgroup`.
- [ ] `nox -s docs`.
- [ ] Commit with LF endings (no plan file in the repo); push; open the PR per
      `docs/development/pull-requests.md`. The PR description names commit `8ec68865` as the
      roadmap record that holds the RM37 contract.

## 5. Studies

No registered study is regenerated. Every change is a message string, a docstring, a test-ledger
kind, or Markdown; no estimate, standard error, fold draw or seed moves. The three edited src
modules appear in study manifests' Python module hashes, which no test gates (CLAUDE.md), so no
`tests/canonical/provenance-revisions.md` row is needed; that table gates container and R-runner
hashes only. `_check_step_rule` keeps its arithmetic. No study reads the three edited
technical-reference pages.

## 6. Risks (all decided)

1. The `assigned_shares` string format of the categorical witness is read from the e2e pattern;
   if the labels render as floats (`0.0=...`), assert on the count of `=` entries and on the share
   of the label that sorts third, not on a literal string.
2. `test_refusals.py` checks `reason[:40] in message`; the new `shifts` text starts "a modified
   treatment policy on a continuous dose", which also satisfies the e2e match.
3. The two `DataError` paths word their messages differently; the doc row and X18(b) name both
   files, so a later unification keeps them true.

## Review disposition

Every finding (1-12) and every decision in `RM37-plan-review.md` is adopted. None is rejected.

| finding | disposition |
| --- | --- |
| 1 table intro overclaims | adopted: scoped intro, `interventions=` redirect sentence, new `incremental=` row (2.2) |
| 2 drop the "five" count | adopted (2.2) |
| 3 fresh frame for the missing-treatment test | adopted, with per-path matches and `NeverFit.calls` reset (2.3) |
| 4 categorical witness asserts on the fit | adopted: `multivalue_panel` + `_linear_settings`, level and finite-mean assertions, collapse mutation (2.1) |
| 5 trim the `shifts` clause | adopted: "a regimen assigns one label per unit at each node" |
| 6 floor comment last | adopted: checklist orders it after the `incremental` suffix |
| 7 X18(b) cell required | adopted (roadmap line 343) |
| 8 supported-estimands intro | adopted (2.3) |
| 9 record pointer | adopted: lines 17-19 untouched; PR description names `8ec68865` |
| 10 "at construction or at `fit`" | adopted (scope-page rows) |
| 11 sibling sweep complete | noted; no further edits |
| 12 provenance | agreed (section 5) |
| decisions: sibling scope, `delta` -> wrong by construction, drop counts, fixture reuse, `interventions` -> redirection, X19 suffix, RM36 stays 0.2 | all adopted |
