# RM37 implementation review

Reviewed `agent/beta-rm37` (commits `4888aa78`, `07f6579b`) in
`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm37` against `RM37-plan.md`,
`RM37-plan-review.md`, and `RM37-progress.md`. Read-only; probes ran with the worktree venv
(`cleverly.__file__` verified under the worktree). Diff: `git diff origin/main...HEAD`,
11 files, +160/-72.

## What I verified

| claim or check | evidence |
| --- | --- |
| `_REFUSED["shifts"]` names categorical nodes, the per-node conditional density, the density ratio in the cumulative product, Theorem 3, and X12 | `src/cleverly/longitudinal/estimator.py:203-210`; `tests/unit/test_refusals.py:255-269` passes; the negative assertion on "binary treatment at every node" is the witness |
| `LTMLE` takes categorical nodes, warns at 10 or more numeric levels, refuses above 20 | `src/cleverly/data/validate.py:62,184` (`MAX_TREATMENT_LEVELS = 20`, `MIN_CONTINUOUS_LEVELS = 10`); `src/cleverly/longitudinal/data.py:1054` (`>= MIN_CONTINUOUS_LEVELS`); `validate.py:283` (`k > MAX_TREATMENT_LEVELS`). The page text "warns at 10 or more ... raises `DataError` above 20" is exact |
| `TypeError` at construction or at `fit` | `estimator.py:341-350`, `:2105` (`where="LTMLE.fit"`) |
| categorical witness fits the third label and reads three shares | `tests/unit/test_refusals.py:272-291`; format matches `tests/e2e/test_ltmle_multivalue.py:96-101`; mutation (c) fails at fit with `DataError` "regimen 'third' assigns 2 at time 1" (progress log). Fitting with label 2 removed is a valid witness that the message's "categorical nodes" claim is exercised |
| missing-treatment paths and files | `validate.py:158` (numeric), `causal_data.py:1200-1204` (non-numeric). Probe: nullable `Int64` with `pd.NA` takes the `validate.py` text; `boolean` and `category` with NA take the `causal_data.py` text. The doc row's "numeric column" / "any other column" split holds |
| `NeverFit` control proves the missing value causes the refusal | `tests/unit/test_drtmle_missing.py:883-933`; both parametrized cases and both controls pass |
| `interventions` redirect names `regimens=` | `_REFUSED["interventions"]` contains "Declare it in regimens="; `test_a_redirection_says_where_to_go_instead` passes |
| floor comment: shortest non-redirect reason is `n_bootstrap` at 163 | probe over `_REFUSED` and `LEDGER`: `[('n_bootstrap', 163), ('incremental', 167), ('intermediate', 171)]` |
| ledger covers every `_REFUSED` key | probe: 12 keys, none missing from `LEDGER` |
| the longitudinal table now lists every non-redirect key | `intermediate`, `shifts`, `incremental`, `delta` ("an outcome missing for a reason other than censoring"), `eliminate` ("eliminating the competing events"), `n_bootstrap` ("full-refit bootstrap") all have rows; the intro no longer counts or claims completeness |
| references and anchors | `docs/references.md:612-622` (Theorem 3, page 853), `:1430-1432` (Kennedy 2019, JASA 114(526)); headings `### X12.`, `### X18.`, `### X19.`, `## Variations`, `## Refused by name`, `### Not written yet` exist |
| X18 part (b) and X12 acceptance bullet rewritten; X12 dependency and tier-e cell cleared; RM37 section deleted; lines 17-19 untouched | `docs/roadmap.md:44-47,73,316,358-359`; `grep -rn "RM37\|rm37" docs src tests README.md` over text files returns nothing |
| no sibling left behind | greps for "binary treatment at every node", "a shift moves a continuous dose", "different estimand" (longitudinal sense), "treatment_delta", "Seventeen", "which five", "five that do not" across `src`, `tests`, `docs` (including `.ipynb`), `README.md`: none. Remaining "different estimand" hits are about other estimands and are true |
| prose ledger | `python -m tests.prose`: no finding on the four touched pages; `tests/unit/test_documentation_prose.py` passes; `tests/prose-report.md` unchanged |
| tooling | `ruff check src tests docs`: clean; `ruff format --check .`: 762 files formatted; all 11 changed files are `eol=lf` in index and worktree |
| affected tests after the final one-line fix | `tests/unit/test_refusals.py test_drtmle_missing.py test_longitudinal_data.py test_datasets_longitudinal.py test_documentation_api.py test_study_provenance.py test_documentation_prose.py test_sequential_design.py test_pooled_longitudinal_targeting.py`: 470 passed; `tests/e2e/test_ltmle.py -k RefusesByName`: 18 passed |
| full fast suite | see the last section |

## Findings

1. **minor. One new table sentence exceeds the 25-word STE limit.**
   `docs/technical-reference/scope-and-refusals.md:401`: "a policy that assigns a distribution
   changes the intervention *density* rather than which label is assigned, so it is not the
   parameter that the sequential regression identifies." is 27 words and carries two ideas
   (what the policy changes; why it is not the identified parameter). `tests.prose` did not flag
   it because that tool reports the longest sentence per file only. Required fix: split at
   "assigned. It is not the parameter ...".

2. **minor. The supported-estimands intro overstates what the numeric message says.**
   `docs/technical-reference/dr-tmle/supported-estimands.md:127-128`: "its message reports the
   missing values". The numeric path's text is "A contains missing or non-finite values"
   (`validate.py:158`); it reports that values are missing, not which. The implementer's
   deviation from the plan ("asks for complete data") was right, since only the non-numeric
   message gives a remedy, but the chosen wording is still inexact. Required fix: "its message
   says that the column contains missing values."

3. **minor. Deviation: the categorical witness runs at `n_folds=3`, not 1.** The plan assumed
   `_linear_settings` defaults to one fold; it carries `n_folds=3`
   (`tests/unit/test_refusals.py:275` asserts 3). Judgement: acceptable. The witness pins the
   claim it exists for (three levels at node 1, third label at share 1, finite mean) and runs in
   under 1.5 s. No fix required; the assertion on 3 documents the deviation.

4. **minor. Deviation: the missed sibling in `tests/unit/test_datasets_longitudinal.py:141`.**
   The old `match=r"split|binary treatment"` matched the retired `_check_step_rule` text; the
   fix to `r"split|binary at every node"` pins the new text. Judgement: correct, and the plan
   review's sibling sweep (finding 11) missed it because the regex, not the message, carried the
   phrase. The re-run of that file and of the full suite below covers the "not rerun" gap.

5. **minor. Deviation: the scope-page sentence after the multi-arm table links X12 instead of
   naming it in plain text** (`scope-and-refusals.md:407-408`). Judgement: an improvement; the
   plan's plain "X12 part (b)" would have been the only unlinked roadmap reference on the page.

No blocker and no major finding. The three roadmap work items are executed, the acceptance
criteria hold (refusal test pins the `shifts` text; both pages agree with the ledger kinds;
`tests.prose` reports no unjudged finding), and the row has left `docs/roadmap.md` with every
cross-reference fixed.

## Notes that need no fix

- `src/cleverly/longitudinal/data.py:1061` keeps a `--` inside a warning string. The STE rule
  applies to reader-facing Markdown, not to runtime messages.
- The witness's share assertion `entries[2][1] == "1"` relies on the labels of `multivalue_panel`
  sorting as `0, 1, 2`, which they do (`tests/e2e/test_ltmle_multivalue.py:96-101` shows the
  sorted-label format). If a later change relabels that fixture, the assertion names the wrong
  entry; the `len(entries) == 3` check still holds.
- Both commits carry a `Co-Authored-By: Claude Opus 5.5` trailer. Not a correctness matter.

## Full fast suite

`pytest -q -n auto --dist loadgroup` on the worktree HEAD (`07f6579b`), worktree venv:
**13538 passed, 171 skipped, 201 warnings in 8:33**. The one failure the implementer saw before
the `test_datasets_longitudinal.py:141` regex fix does not recur.
