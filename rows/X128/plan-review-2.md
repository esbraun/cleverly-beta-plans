# X128 plan review 2 (rev 2)

**Verdict: amend then implement.**

Scope: a narrow repeat review. It checks that each review-1 finding is fixed by the rev 2 text and
that the changed text adds no new problem (`git diff 52eb8a4 -- rows/X128/plan.md`). Code:
cleverly-tmle `main` @ 3adb64f, read only. No repository file was edited.

Counts: blocker 0, major 1, minor 3, nit 2.

## Review-1 findings

| finding | fixed by rev 2 | evidence |
| --- | --- | --- |
| M1 | yes | `plan.md:170-176`: re-execute with `scripts/execute_notebook.py`, no hand re-stamp, runtime test with and without `-m slow` |
| M2 | yes (see n1) | `plan.md:80-82` |
| M3 | yes | `plan.md:83-85` (row renamed, moved after "default simultaneous bands"; casefold d < e < f holds), `:139` (all of `test_method_evidence.py`), `:171` (notebook table text) |
| M4 | partly; the narrowed module rule adds a new defect (R1), and two kept references are not protected (R2) | `plan.md:116-124` |
| m1 | yes | `plan.md:41` |
| m2 | yes | `plan.md:169, 179-186` |
| m3 | partly; the widened grep misses the helpers it is meant to catch (R3) | `plan.md:43, 124` |
| m4 | yes, with one imprecise sentence (R4) | `plan.md:162-167` |
| m5 | yes | `plan.md:78-79`; the notes are at `src/cleverly/variable_importance.py:204, 234, 241` |
| m6 | yes. The rule "every `tests/unit/test_*.py` the diff touches" is complete, though the 18 files are not all named | `plan.md:134-144` |
| N1 | yes | `plan.md:60-61` |
| N2 | yes | `plan.md:128-132` |

## Findings

### R1 (major). The first replacement rule now rewrites function references into the module name

Evidence: `plan.md:116-118` runs `cleverly.variable_importance` -> `cleverly.exposure_ranking`
first, and drops rev 1's trailing dot. `cleverly.variable_importance` is also the public
function's dotted name, so the rule also rewrites these references, which name the function:
- `:func:` references to the function become references to the module:
  `src/cleverly/estimators/tmle.py:1476, 4352, 4490`,
  `src/cleverly/datasets/discharge_practices.py:262, 304` (See Also) and
  `tests/unit/test_selector_path_inference_reach.py:8`.
- The autosummary entries `docs/api/object-index.rst:146-147` and
  `docs/api/results-assessment.md:42-43` become `cleverly.exposure_ranking` (the module) and
  `cleverly.exposure_ranking_plan`, which does not exist.
- `docs/development/release-notes-0.2.7.md:90` is rewritten, though `plan.md:93-94` keeps it as
  history.

The other reading of `plan.md:117-118`, with the rule limited to `src/`, fails too. The bare-name
pass would then turn the test imports `from cleverly.variable_importance import ...` (for example
`tests/unit/test_ctmle.py:47`, `tests/studies/variable_importance.py:304`) into
`cleverly.rank_exposures`, which is the hazard the step order exists to prevent.

Fix: run the module rule on `cleverly.variable_importance.` (dot) and
`from cleverly.variable_importance import` / `import_module("cleverly.variable_importance")`
everywhere except `tests/canonical/**` and the past release notes. Run the relative-import rule in
`src/`. Then let the function rules rewrite `cleverly.variable_importance_plan` and
`cleverly.variable_importance` (no dot) to `cleverly.rank_exposures_plan` /
`cleverly.rank_exposures`.

### R2 (minor). The bare-name lookbehind misses two kinds of kept study references

Evidence: the lookbehind at `plan.md:119-120` (`studies.`, `studies/`, `canonical/`, `cleverly-`)
misses two kinds of kept reference:
- `from tests.studies import variable_importance as study` / `variable_importance_law` /
  `variable_importance_properties`, at `tests/unit/test_variable_importance_design.py:21-23` and
  `tests/studies/variable_importance_properties.py:68-69`.
- The kept file name `test_variable_importance_design.py`, cited at
  `test_method_evidence.py:2931`, `descriptions.py:13117` and
  `method-evidence/variable-importance.md:63`. It is preceded by `test_`, so it is caught unless
  the pattern has a word boundary.

The protected-token list (`plan.md:121`) names "study module paths", which covers neither form
clearly. Fix: add `import ` after `tests.studies` and the design-test file name to the protected
tokens, or anchor the bare-name pattern with `\b`.
The two `tests/canonical/property_differential.py` hits (`:97` comment, `:107` string) name the
kept properties module and stay. The exception at `plan.md:122-123` should say "no change" or be
dropped.

### R3 (minor). The residual grep misses the underscore-prefixed helpers

Evidence: in `grep -rIn -i "variable.importance\|\bimportance"` (`plan.md:124`), `\b` does not
match between `_` and `i`. The grep therefore misses `_importance_replayability`
(`assessment.py:2307, 2398`), `_importance_frame` (`_capability_sweep_support.py:1603, 1621`) and
`read_importance` (`summary_fixtures/_point_readers.py:465`), which are the helpers that
`plan.md:43` renames. It also has no `--exclude-dir=.git`. Fix:
`grep -rIn -i --exclude-dir=.git "importance"`. Generic uses such as importance weights are a
short list to waive.

### R4 (minor). The new framing sentence says both R functions target this causal parameter

Evidence: `plan.md:165-166` says `tmle3_vim` and `varimpact` "call this causal target 'variable
importance'". The evidence page it cites says that `varimpact` "targets a data-adaptive CV-TMLE
parameter" (`method-evidence/variable-importance.md:13-14`), which is a different target. Fix:
"R packages that estimate related causal targets (`tmle3_vim`, `varimpact`) name them 'variable
importance'".

### n1 (nit). The M2 step drops the check of the render's side reports

`plan.md:80-82` leaves out review 1's check that the `red_cells.report()` / `navigation.report()`
diff from the render (`document.py:1384-1391`) is empty or limited to this study.

### n2 (nit). Section 0 no longer describes the framing sentence

`plan.md:19-21` still says that the framing states only what the docstring states. Rev 2's
sentence also names the R functions and permutation importance and SHAP values. Update the
bullet.

## Remediation (plan rev 3)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| R1 | adopted | 3 | module rules match only module forms; a bare `cleverly.variable_importance` is the function |
| R2 | adopted | 3 | `from tests.studies import variable_importance` and the design test's file name protected |
| R3 | adopted | 3 | residual grep is `-i "variable.importance\|importance"` with `--exclude-dir=.git` |
| R4 | adopted | 0, 7 | the sentence says only that the R functions are named for variable importance; the varimpact target is noted as different |
| nit 1 | adopted | 1 | red_cells and navigation side reports checked |
| nit 2 | adopted | 0 | section 0 describes the framing sentence |
