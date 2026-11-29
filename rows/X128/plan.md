# X128 plan: rename `variable_importance` to `rank_exposures`

Rev 4, 2026-11-29

Base: cleverly-tmle `main` @ 3adb64f (after X125, #875 and #888). Branch
`claude/project-thread-4ap9ln`. Not a roadmap item: a rename with a docs review, no new method,
no study, no rerun.

## 0. Sources read

- Eric, 2026-11-29 (X125 thread): rename the method because "variable importance" is easily
  confused with methods that explain a model's predictions; asked for a docs review of every
  place the method appears.
- cleverly-tmle `CLAUDE.md`, "Compatibility": no backward compatibility for the public API, and
  "Do not write ... deprecated aliases ... Remove or rename the old thing, and update its callers,
  tests, and docs in the same change." This settles the alias question (section 1).
- cleverly-tmle `CLAUDE.md`, "Tests and tooling", and `tests/canonical/provenance-revisions.md`:
  never rewrite a recorded hash; a manifest records what ran.
- No paper is cited anew. The framing sentence (section 7) states what the method's own
  docstring states (one causal effect per candidate, each its own intervention), contrasts it
  with model-explanation measures without citing them, and names the R functions `tmle3_vim` and
  `varimpact` only as functions named for variable importance, as the evidence page already
  cites them.

## 1. Scope

Ships, in one cleverly-tmle PR:

| old | new | why |
| --- | --- | --- |
| `cleverly.variable_importance(...)` | `cleverly.rank_exposures(...)` | Eric's name; matches the guide title "Rank candidate exposures" and the notebook `ranking-exposures` |
| `cleverly.variable_importance_plan(...)` | `cleverly.rank_exposures_plan(...)` | keeps the run/plan pair adjacent, as `variable_importance` / `variable_importance_plan` were |
| `VariableImportanceResult` | `ExposureRankingResult` | result classes are nouns ending in `Result` (`TMLEResult`, `CausalResult`) |
| `VariableImportanceEntry` | `ExposureRankingEntry` | one row of that result |
| `ImportanceFacts` | `ExposureRankingFacts` | "importance" alone keeps the confusable word |
| module `cleverly.variable_importance` | `cleverly.exposure_ranking` | a module named like the function is shadowed by the function in `cleverly/__init__.py` (today `cleverly.variable_importance` is the function, not the module); a noun module name avoids it |
| `cleverly.variable_importance.variable_importance_support` | `cleverly.exposure_ranking.exposure_ranking_support` | follows the module |
| `cleverly._importance_assessment` | `cleverly._exposure_ranking_assessment` | follows the module |
| assessment family `"variable_importance"` (`assessment_family`, `_FAMILY`, `assessment.py:364`, `:2306`) and the capability-sweep kinds `variable_importance*` | `"exposure_ranking"`, kinds `exposure_ranking*` | the family names the result type |
| `VARIABLE_IMPORTANCE_STUDY` (value `"variable-importance"`) | `EXPOSURE_RANKING_STUDY`, value unchanged | constant names the claim's owner; the value is the study slug (below) |
| summary title `IMPORTANCE_TITLE = "Variable importance"` (`_summary/vocabulary.py:3711`) | `EXPOSURE_RANKING_TITLE = "Exposure ranking"` | user-visible heading |
| prose "a variable-importance run" in docstrings and refusal messages (`assessment.py`, `plotting/_diagnostics.py:1040`, `plotting/_confounding.py:1415`, `_importance_assessment.py:517`, `validation/_refute_checkpoint.py`, `estimators/tmle.py`, `datasets/discharge_practices.py`) | "an exposure ranking" / "a `rank_exposures` run" | user-visible text |
| unit test files `tests/unit/test_variable_importance.py`, `_max_t`, `_plan`, `_retention` and test names | `test_rank_exposures*.py`, names to match, every docs citation of their paths updated | `test_variable_importance_design.py` keeps its name: it tests the kept study's design, as `test_option_stopping_*_design.py` do |
| user guide `docs/user-guide/variable-importance.md` | `docs/user-guide/rank-exposures.md` | page name follows the function; its title is already "Rank candidate exposures" |
| private helpers `_importance_summary`, `_importance_replayability`, the sweep helpers `fit_variable_importance*`, the summary-fixture cases `"importance*"` and `read_importance` | `exposure_ranking` forms | no confusable word left in the tree outside the kept study keys |
| `docs/technical-reference/validation-methods.md#variable-importance` section | heading "Exposure ranking" (anchor `#exposure-ranking`) | |

**No deprecated alias.** The package is beta (0.2.9 on PyPI), and `CLAUDE.md` forbids deprecated
aliases and refusals that only name a removed keyword. `from cleverly import variable_importance`
raises `ImportError` after this PR; the next release notes state the rename in their
breaking-changes list (the PR body carries the line for the release thread, since release notes are
written at release time, `docs/development/releases.md`).

**Kept as recorded: the study's identity.** The registered study keeps its slug
`variable-importance`, its artifact folder `tests/canonical/variable_importance/` and file names
(`variable-importance-replicates-*.csv`), its implementation label
`cleverly-variable-importance` (written in every row of `summary.csv` and
`performance-tests.csv`), its manifest, its runner and properties modules
`tests/studies/variable_importance*.py` (named in the manifest's `study_module_sha256` and gated
for completeness by `tests/unit/test_study_provenance.py`), its clause-binding keys
(`tests/canonical/clause-bindings.csv:2142-2159`), and its evidence page file
`docs/technical-reference/method-evidence/variable-importance.md` (kept beside the slug so its
links stay stable; no test requires the stem to equal the slug). Renaming any of these rewrites committed artifact bytes or the hashes of what ran,
which `CLAUDE.md` forbids, or needs a regeneration, which a rename must not trigger. They take the
new name at the study's next regeneration for another reason; the plan records that here, not as
a new row. What does change on the study side, all result-neutral:

- the record's display `name` ("variable importance with step-down max-T adjustment" to
  "exposure ranking with step-down max-T adjustment") and `anchor`, with the page title to match
  (`test_each_study_page_is_titled_by_its_record_name`; the manifest's `study` field is not
  compared to the record, checked at `tests/unit/test_method_evidence.py:565-594`);
- the study modules' calls (`from cleverly import variable_importance` to `rank_exposures`) and
  their docstrings; `CONFIGURATION["fit"]` text names `rank_exposures(...)`. The manifest keeps the
  text that ran; `configuration` is compared only on replicates, n, seed, policy, margins and
  bounds (`test_method_evidence.py:565-594`). Python module hashes are not gated, so no ledger
  entry is needed; the study module list is unchanged, so `test_study_provenance.py` is unaffected;
- the `IMPLEMENTATIONS["cleverly-variable-importance"]` display text and the
  `descriptions.py:13114` comment;
- `src/cleverly/_support_rows.py:7405` exemption text (the key stays the slug);
- the support notes that name the study (`exposure_ranking_support`) print the slug as a code id,
  "the `variable-importance` study", so a reader sees an identifier, not the old method name;
- the evidence page's generated accuracy table is re-rendered with
  `python -m tests.studies.evidence.document --slug variable-importance` after the
  `IMPLEMENTATIONS` text changes (a page render from committed artifacts, not a rerun), with its
  `red_cells` and `navigation` side reports checked to change nothing;
- the validation-grid row (`method-evidence/validation-grid.md`) takes the new record name
  exactly and moves to its case-folded place within "Intervals, bands and the bootstrap", after
  "default simultaneous bands ...".

Other studies' manifests record `src/cleverly/variable_importance.py` among the package sources
that ran (`tests/canonical/tmle3/manifest.json:629` and about 30 others, plus
`tests/canonical/seed-repair-plan.json:5695`). They are left as recorded: they describe the bytes
that ran, and package source hashes are not gated.

Out of scope: any change to what the method computes, its defaults, refusals' conditions, or
its tests' expectations beyond names and text. Past release notes (`release-notes-0.2.7.md`,
`release-notes-0.2.9.md`) are history and keep the old name. `reviews/notebook-review/` probe
files are an archived review; only `probes/ranking-exposures/sweep.py` (a runnable script) is
updated so it still imports.

## 2. Theory

None changes. The estimand, influence curves and the step-down max-T are untouched.

## 3. Code

1. `git mv src/cleverly/variable_importance.py src/cleverly/exposure_ranking.py` and
   `git mv src/cleverly/_importance_assessment.py src/cleverly/_exposure_ranking_assessment.py`;
   rename the identifiers in section 1 across `src/` (`__init__.py:127-132, 169, 219-226`, with
   `__all__` re-sorted; `assessment.py`, `plotting/_diagnostics.py:1032-1040`,
   `plotting/_confounding.py`, `validation/_refute_checkpoint.py`, `estimators/tmle.py:1335,
   1476, 4352, 4490`, `datasets/discharge_practices.py:262, 304`, `_support_rows.py:7405-7408`,
   `_summary/vocabulary.py:3711`).
2. Module docstring of `exposure_ranking.py` (today "Exposure-wise variable importance from
   explicitly repeated target parameters") reworded to "Rank candidate exposures by causal
   effect estimates ...". The `rank_exposures` docstring's first line "Estimate one causal
   importance parameter per candidate exposure" becomes "Estimate one causal effect per
   candidate exposure, and rank the candidates by multiplicity-adjusted p-values."
3. Order of mechanical replacement (so module paths do not become function names): module paths
   first, matched only in module forms: `cleverly.variable_importance.` (with the dot),
   `from cleverly.variable_importance import`, `import_module("cleverly.variable_importance")`,
   `` :mod:`cleverly.variable_importance` ``, `src/cleverly/variable_importance.py`, and the
   relative imports `from .variable_importance` / `from ..variable_importance`. A bare
   `cleverly.variable_importance` (a `:func:` reference, an API index entry) names the function
   and goes to `cleverly.rank_exposures` with the function rule. Then `variable_importance_plan`,
   `variable_importance_support`, the classes, the bare function name with a negative lookbehind
   for `studies.`, `studies/`, `canonical/` and `cleverly-`, and with
   `from tests.studies import variable_importance` and the file name
   `test_variable_importance_design.py` protected, then the family string. The kept keys
   (slug, label, folder, study module paths, clause subjects, pilot CSVs, `regenerate.py`) are
   protected tokens during the pass, and `tests/canonical/**`, `docs/development/release-notes-*`
   and `reviews/notebook-review/` (except `probes/ranking-exposures/sweep.py`) are excluded from
   every pass. The residual check after the pass is
   `grep -rIn -i --exclude-dir=.git "variable.importance\|importance"`, each hit matched to the
   keep list (this also catches the `_importance_*` and `read_importance` helpers), run outside the kept paths, which `git diff --stat` checks separately.

## 4. Tests

Renames only. No new test: `test_every_root_export_is_in_the_python_api` and
`test_the_object_index_is_an_importable_documented_public_contract`
(`tests/unit/test_documentation_api.py`) already require each root export to be documented and
importable, and a list of removed names would keep them in the tree. The implementation review
greps the tree (section 3, step 3).

Targeted runs (cloud: targeted only): every `tests/unit/test_*.py` the diff touches (the
renamed method tests, `test_variable_importance_design.py`, and the 18 importer files the grep
finds, among them `test_capability_row_sweep`, `test_sweep_coverage`,
`test_plotting_result_matrix`, `test_planned_refits`, `test_refute_checkpoint`,
`test_estimator_contract`, `test_summary_coverage`, `test_support_surfaces`), all of
`test_method_evidence.py`, `test_study_provenance.py`, `test_documentation_links.py`,
`test_documentation_api.py`, `test_docs_map.py`, `test_docs_impact.py`,
`test_documentation_prose.py`, `test_documentation_capability_map.py`,
`test_documentation_runtime.py` (with `-k ranking -m slow` too), ruff over the tree, mypy on
`src`, and `nox -s docs` (the docs CI job builds with `-W`). The `property-differential` CI job
runs on any `src/cleverly/` change and should stay neutral.

## 5. Studies

None. No result-determining change: the study modules change only names and text. No rerun.

## 6. Plots and assessment

Unchanged in behaviour: every operation routes as today under the renamed family. The
capability-sweep kinds and plot result matrix entries are renamed one for one
(`tests/unit/_capability_sweep_support.py:3648-3949`, `test_plotting_result_matrix.py:1582-1629`,
`test_sweep_coverage.py:147`). No result class, method, engine, target or estimand is added; the
result class and family are renamed.

## 7. Docs

Docs review of every page that names the method, fixing names, links and the framing:

- `docs/user-guide/rank-exposures.md` (renamed): new names in code and prose; the existing
  "not a predictive feature-importance score" paragraph (under "What each row estimates") is
  expanded rather than duplicated: permutation importance and SHAP values describe how much a
  fitted prediction model relies on a column; R functions that estimate related causal targets,
  `tmle3_vim` and `varimpact` (the evidence page cites both and says `varimpact` targets a
  different, data-adaptive parameter), are named for "variable importance", and `cleverly` names
  its function `rank_exposures` so it is not read as a predictive measure. No claim about the wider literature is made.
- `docs/user-guide/index.md:45`, `capabilities.md`, `run-time-and-memory.md`,
  `topics/estimands.md` (link at :14 and the toctree entry at :24): names and links.
- `docs/examples/ranking-exposures.ipynb`: code cells (`rank_exposures`, `rank_exposures_plan`),
  markdown links to the renamed page and anchor, and the evidence-table link text (the new record
  name). The execution stamp hashes every code cell and output
  (`tests/unit/test_documentation_runtime.py:454-489`, `tests/notebooks.py:222-282`), so the
  notebook is re-executed with `python scripts/execute_notebook.py` on a committed tree (a
  hand-edited output or stamp would be a forbidden re-stamp); then
  `pytest -q tests/unit/test_documentation_runtime.py -k ranking`, with and without `-m slow`.
- `docs/examples/index.md:275`: link text and anchor.
- `docs/api/object-index.rst`, `docs/api/results-assessment.md`: the API entries.
- `docs/technical-reference/validation-methods.md` (section renamed, and its internal link at
  :856), `scope-and-refusals.md`, `inference.md` (:986 link and text), `point-treatment-tmle.md`, `collaborative-tmle.md`, `dr-tmle/theorem.md`,
  `evidence.md`, `index.md`, `method-evidence/index.md`, `method-evidence/validation-grid.md`,
  `method-evidence/variable-importance.md` (title and prose; file name kept, section 1),
  `references.md:2435, 2440`, `architecture-invariants.md`, `roadmap-delivered.md` (the X125,
  X114 and X104 entries keep their history but name the method and link the page by their current
  names). Every `#variable-importance` fragment and every `variable-importance.md` link outside
  `method-evidence/` is rewritten.
- `README.md` if it names the method (grep finds none today).
- `tests/docs_map.py:123, 614-620`: the area's names and paths; `tests/prose-report.md`
  regenerated with `python -m tests.prose --update`, dispositions carried to the renamed page's
  rows.
- `python -m tests.docs_impact --worktree --body-file <draft>` run before the PR, every listed
  page read; waivers only with a true reason.

## 8. Order of work

1. This plan, plan review, remediation.
2. Implementation on `claude/project-thread-4ap9ln` (code, tests, docs together; one commit per
   layer).
3. Implementation review (fresh subagent), then a docs review (fresh subagent) that reads every
   page in section 7 against the diff; remediation and repeats until clean.
4. Targeted tests, ruff, mypy, `nox -s docs`; open the PR; admin-merge on green CI; tell the
   coordinator; `close-row X128` in the plans PR that follows.

No dependency on other rows. Open rows that call `variable_importance` on their branches: none
found by grep of open TRACKER rows (X125 closed). Any thread whose branch later conflicts takes
the new names from main.

## 9. Open questions

None. Review 1 confirmed `ExposureRankingResult` (every result class carries the suffix) and
keeping the slug until the study's next regeneration (section 1).
