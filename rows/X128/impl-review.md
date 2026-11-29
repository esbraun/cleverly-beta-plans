# X128 implementation review

Diff: `git -C /home/user/tmle-x128 diff 3adb64f fc6f5ec` (3 commits, 75 files). Reviewed against
plan rev 3 (rev 3 landed during the review; it differs from rev 2 in the module-path rules, the
residual grep, and the framing paragraph of section 7) and `.claude/rules/docstrings.md`.
Read-only review. No tests were run.

## Verdict: fix then merge

The mechanical rename is consistent. Imports, `__all__` (root and module), the API index, the
family and kind keys, the capability sweep, the plot matrix, the allow-lists keyed by file name,
the docs links and anchors, the docs map, and the prose ledger all use the new names. No module
path became a function name, and no function name became a module or family. The kept study
identity is intact: slug, `cleverly-variable-importance`, `tests/studies/variable_importance*.py`,
`tests/canonical/variable_importance/`, the evidence page file, `test_variable_importance_design.py`
and its `allowed = {"variable_importance.py", ...}`, and the registry alias `VARIABLE_IMPORTANCE`.

Checks (2) to (4) are clean:

- The diff changes nothing under `tests/canonical/`. No manifest, clause binding or recorded hash
  is rewritten. `property_differential.py` names only the kept `variable_importance_properties`
  module, so it needs no comment edit.
- Every shared test and allow-list edit is a one-for-one rename. No entry, kind, parametrization
  or assertion is dropped or loosened.
- The notebook diff is rename text, the title "Exposure ranking", the execution timestamps, and the
  stamp. No number moved.
- On the evidence page, only names change (144 function-name swaps plus the title, the support
  function and the class).

What remains: one claim in the user guide that the sources do not support, the private helpers
that the plan listed for renaming but that kept the old names, and residual prose.

## Findings

### 1. Major: the framing paragraph claims what the plan excludes, and misdescribes `varimpact`

`docs/user-guide/rank-exposures.md:84-86`: "The TMLE literature and R packages such as `tmle3` and
`varimpact` call the causal target here *variable importance*".

- Plan rev 3, section 7, says "No claim about the wider literature is made". This sentence makes
  one.
- The evidence page (`method-evidence/variable-importance.md:13-15`) says `varimpact` targets a
  *different*, data-adaptive CV-TMLE parameter, so "the causal target here" is wrong for it.

Fix: use the rev 3 wording, for example: "R functions that estimate related causal targets, such
as `tmle3_vim` and `varimpact`, are named for *variable importance*; `cleverly` names its function
`rank_exposures` so that it is not read as a predictive measure." Drop "The TMLE literature".

### 2. Major: private helpers that the plan scoped for renaming keep "importance"

Plan section 1 lists `_importance_summary` and `_importance_replayability` ("no confusable word
left in the tree outside the kept study keys"). The rev 3 residual grep (`importance`, unanchored)
finds these:

- `src/cleverly/exposure_ranking.py:615, 648` `_importance_summary`
- `src/cleverly/assessment.py:2307, 2398` `_importance_replayability`
- `tests/unit/_capability_sweep_support.py:49` alias `importance_assessment`, used at :3887-3888,
  :3936, :4256, :4263; helpers `_importance_frame` and `_importance` at :1603, :1614, :1621,
  :1631-1653
- `tests/unit/test_support_surfaces.py:103, 119` `importance()`
- `tests/unit/test_ctmle.py:1228, 1231` local `importance`

Fix: rename them to `_exposure_ranking_summary`, `_exposure_ranking_replayability`,
`ranking_assessment`, `_ranking_frame`/`_ranking`, `ranking()` and `ranking`. These are pure
renames.

### 3. Minor: residual prose still uses the old method name

- `docs/roadmap-delivered.md:33` (X104 entry): "and variable importance runs each operation ...
  ([variable importance](technical-reference/validation-methods.md#exposure-ranking))". Plan section
  7 says the X104 entry names the method by its current name. Change both to "exposure ranking".
- `docs/technical-reference/scope-and-refusals.md:157`: the link text "[variable importance]" sits
  on an `#exposure-ranking` link. Change it to "[exposure ranking]".
- `docs/technical-reference/evidence.md:577`: "the registered [variable-importance study]".
  `validation-methods.md` uses "[`variable-importance` study]". Use the same code-id form here.
- `tests/unit/test_estimated_weight_status.py:178`: "the importance table". Change to "the ranking
  table".

### 4. Minor: the docstrings drop the ranking criterion and state a wrong one

- `src/cleverly/exposure_ranking.py:1`: "Rank candidate exposures by their causal effects". The
  function orders rows by adjusted p-value (`order = sorted(..., key=adjusted[index])`, :1264), not
  by effect size.
- `src/cleverly/exposure_ranking.py:1050`: "..., and rank the candidates." The plan (section 3.2)
  says "... by multiplicity-adjusted p-values".

Fix: module docstring "Rank candidate exposures by multiplicity-adjusted p-values, from explicitly
repeated target parameters."; function summary as the plan gives it.

### 5. Minor: grammar in a touched docstring

`src/cleverly/assessment.py:5615`: "A exposure-ranking report". Change to "An exposure-ranking
report". It is the only `a exposure` in the tree.

### 6. Nit: the pinned-root set is out of alphabetical order

`tests/unit/test_estimator_contract.py:185-187`: `ExposureRanking*` sits after `TruncationCurve`,
where the `VariableImportance*` names were. It is a set literal, so the test is unaffected. Move
the three names after `CrossFitting` to keep the list scannable.

### 7. Nit: single backticks in the runtime support notes

`src/cleverly/exposure_ranking.py:204, 234, 241` print "The `variable-importance` study" in plain
text reasons, which show the backticks literally in `summary()` and `to_frame()`. Every other
support note prints the slug bare (`test_continuous_survival_functionals.py:424`). Plan m5 chose
this, so keep it if that was deliberate. Otherwise the bare slug is enough, because the hyphenated
slug already reads as an identifier.

### 8. Nit: the notebook's stream chunking changed

`docs/examples/ranking-exposures.ipynb`, the `assessment` cell: the re-execution split one stdout
stream into two with identical text. This comes from flushing, it is benign, and it is covered by
the new stamp. No action.

## Not checked

- Tests, ruff, mypy and `nox -s docs` were not run, by instruction. `.pytest_cache` in the
  worktree lists `tests/unit/test_rank_exposures_design.py::*` as failed. That file does not exist,
  so the entries look stale from an intermediate state of the other process. Confirm the targeted
  run on the final tree.
- `tests.docs_impact` was not run.

## Remediation (cleverly-tmle `x128-impl` after fc6f5ec)

| finding | adopted | change |
| --- | --- | --- |
| 1 | adopted | user guide sentence: "Some causal-inference tools, such as R's `tmle3_vim` and `varimpact`, use the name *variable importance* for related causal targets" |
| 2 | adopted | `_exposure_ranking_summary`, `_exposure_ranking_replayability`, `ranking_assessment`, `_exposure_ranking_frame`, `_exposure_ranking`, `ranking()`, the `test_ctmle` local |
| 3 | adopted | X104 delivered row, refusal-table link text, `evidence.md` code id, "ranking table" comment |
| 4 | adopted | module summary "by the evidence for a causal effect of each"; function summary "rank them by adjusted p-value"; Returns says the sort order |
| 5 | adopted | "An exposure-ranking report", and the line-broken "A / exposure-ranking" cases |
| 6 | adopted | `ExposureRanking*` moved to their alphabetical place |
| 7 | rejected | single backticks mark the slug as an identifier in a plain-text note; the summary renders notes as text, and the docs review asked for exactly this form |
| 8 | rejected | the executor's own chunking; the text is identical and the stamp is the executor's |
