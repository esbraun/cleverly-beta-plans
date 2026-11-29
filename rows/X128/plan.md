# X128 plan: rename `variable_importance` to `rank_exposures`

Rev 1, 2026-11-29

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
- No paper is cited anew. The framing sentence (section 7) states only what the method's own
  docstring states (one causal parameter per candidate, each its own intervention), and contrasts
  it with model-explanation measures without citing them.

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
| unit test files `tests/unit/test_variable_importance*.py` and test names | `test_rank_exposures*.py`, names to match | |
| user guide `docs/user-guide/variable-importance.md` | `docs/user-guide/rank-exposures.md` | page name follows the function; its title is already "Rank candidate exposures" |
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
`docs/technical-reference/method-evidence/variable-importance.md` (every evidence page is named by
its slug). Renaming any of these rewrites committed artifact bytes or the hashes of what ran,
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
- `src/cleverly/_support_rows.py:7405` exemption text (the key stays the slug).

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
   first (`cleverly.variable_importance.` / `.variable_importance import` / `..variable_importance`
   to `exposure_ranking`), then `variable_importance_plan`, `variable_importance_support`, then the
   classes, then the bare function name, then the family string. Skip the study slug, the
   implementation label, the artifact folder, the study module paths and the clause-binding keys
   (section 1). Every remaining `variable_importance` / `variable-importance` hit after the pass is
   listed and checked against that keep list.

## 4. Tests

Renames only, plus two guards:

- A test that `cleverly` exports `rank_exposures`, `rank_exposures_plan`, `ExposureRankingResult`,
  `ExposureRankingEntry`, `ExposureRankingFacts` and none of the old names (`hasattr(cleverly,
  old)` false for each). This is a test of the rename, not a refusal that names the removed
  keyword, so `CLAUDE.md` allows it. It fails if an alias is reintroduced.
- A repo-wide scan test is not added (it would have to whitelist the kept study keys and history);
  instead the implementation review greps the tree (section 3, step 3).

Targeted runs (cloud: targeted only): every renamed `tests/unit/test_rank_exposures*.py`,
`test_capability_row_sweep.py`, `test_sweep_coverage.py`, `test_plotting_result_matrix.py -k
exposure`, `test_planned_refits.py`, `test_refute_checkpoint.py`, `test_estimator_contract.py`,
`test_summary_coverage.py`, `test_support_surfaces.py`, `test_method_evidence.py -k
variable-importance or title`, `test_study_provenance.py -k variable-importance`,
`test_documentation_*.py` for the renamed pages and notebook, `test_documentation_prose.py`, the
files of `tests/unit` that import any renamed name (from the grep), plus ruff and mypy on `src`,
and `nox -s docs` (the docs CI job builds with `-W`).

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

- `docs/user-guide/rank-exposures.md` (renamed): new names in code and prose; one added
  paragraph near the top: each row estimates the effect of intervening on that candidate while
  holding the adjustment set, which is a causal question; it is not a measure of how much a
  prediction model relies on a feature (permutation importance, SHAP values and similar answer
  that question, and a feature can matter to a prediction without any effect of intervening on
  it). Older TMLE literature calls this target "variable importance"; `cleverly` names it by what
  it does. No citation is added (no new source read; section 0).
- `docs/user-guide/index.md:45`, `capabilities.md`, `run-time-and-memory.md`,
  `topics/estimands.md`: names and links.
- `docs/examples/ranking-exposures.ipynb`: code cells (`rank_exposures`, `rank_exposures_plan`),
  markdown links to the renamed page and anchor, and the stored output of the summary cell (its
  title line, re-centred as the renderer centres it). The notebook is re-executed only if the
  documentation runtime test compares outputs it cannot match by the edit; its refit cells run
  under `pytest -q tests/unit/test_documentation_runtime.py -k ranking -m slow` (CLAUDE.md), and
  `tests/unit/tutorial_semantics/ranking_exposures.py` is updated.
- `docs/examples/index.md:275`: link text and anchor.
- `docs/api/object-index.rst`, `docs/api/results-assessment.md`: the API entries.
- `docs/technical-reference/validation-methods.md` (section renamed), `scope-and-refusals.md`,
  `inference.md`, `point-treatment-tmle.md`, `collaborative-tmle.md`, `dr-tmle/theorem.md`,
  `evidence.md`, `index.md`, `method-evidence/index.md`, `method-evidence/validation-grid.md`,
  `method-evidence/variable-importance.md` (title and prose; file name kept, section 1),
  `references.md:2435, 2440`, `architecture-invariants.md`, `roadmap-delivered.md` (the X125
  entry keeps its history but names the method by its current name).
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

1. Name the result `ExposureRanking` rather than `ExposureRankingResult`? Recommended:
   `ExposureRankingResult`, matching every other result class.
2. Rename the study slug now by rewriting artifacts? Recommended: no (section 1); it waits for
   the next regeneration.
