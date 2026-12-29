# X335 build report

## Open question

**Where should the plan declaration live in provenance?** Section 3.5 asks for the switch in both the config and provenance. On e9daf368 the declaration is in `LongitudinalConfig.regimens`. The provenance record has no plan declaration. Its data, design and fold fingerprints describe the same inputs in both fits. Its protocol fingerprint belongs to a study protocol. I kept the assigned-arm digest and provenance schema intact. The declaration and repr distinguish the options. An independent provenance distinction and a test for it remain open. This reproduction printed different declarations followed by `True`.

```python
from tests.unit.test_longitudinal_learned_regimen import fit
from cleverly.longitudinal import LearnedRegimen

a, b = [fit(regimens=LearnedRegimen(fold_covariance=x)) for x in (True, False)]
print(a.config.regimens, b.config.regimens)
def stable(result):
    return {k: v for k, v in result.provenance.to_dict().items() if k != "created_utc"}
print(stable(a) == stable(b))
```

## Implementation and departures

I used revision 5 at `eec216bb3737fbde39cb3ebd8c190768501def5c` against `e9daf3680ccdfdd9202ea67873e17a4f4223314b` on `codex/x335`. The default adds the positive part of the signed cross-product to the curve variance. Each unordered pair has one training complement and supplies two weighted sums. Known factors follow the panel. The trim threshold stays shared. The fit keeps the curve interval when a pair fails, warns with the fold numbers and reports `no_fold_covariance`. Two folds and opt-out also use that qualifier. Every learned regimen reads experimental.

* Section 3.5 is open as above. No new provenance field or fingerprint meaning was chosen.
* The study declaration stays provisional, outside the completed evidence registry. Its page sits in technical reference while results are pending. For sizing, the driver divides the aggregate 0.10 miss allowance evenly among 15 cells to decide when to request more pilot data. This is a sizing assumption. The gate definitions remain unchanged. Sizing and study draws have separate streams. Smoke draws have separate streams again.
* I inadvertently included the notebook's in-memory cell execution test on the baseline in the first search batch. By the time I identified the test, it had finished. I excluded that one case from the changed-tree run and the comparison. The notebook file and stored outputs were untouched. Sphinx had notebook execution off. The requested notebook refresh, real sizing run, study and full standing forecast remain open. No study measurements are inferred from the smoke draws. The three existing declarations retain their historical row identifiers. The active registry excludes those rows.
* I kept scratch files in `tmp/` beside the worktree. I made no commit or push.

## Section 4

The mutations used temporary in-process replacements and restored the original functions after each run. Every named mutation below failed its witness. The trial log is [mutations.log](tmp/mutations.log) and the worker check is [worker3.log](tmp/worker3.log).

| Witness | Mutation and result |
|---|---|
| 4,096-sample identity with the package curve | Leave out only one fold, use fold Q2. Both failed. |
| C against independent fits at two, three and four nodes | Replace products with squares, give unequal folds equal mass, omit clipping. All failed. |
| Rare arm and known mechanism | Use the shared label to read the fit's mechanism, use observed fold probabilities. Both failed. |
| Pair rules and regressions | Train outside only v. Locality failed. |
| First-only and second-only effects | Drop each residual in turn. Both failed. |
| Fixed rules and constant regressions | Omit the pair part of T. Exact zero failed. The refitted mechanism also has a nonzero witness. |
| Continuous outcome | Keep C on the unit scale. The factor of 100 failed. |
| Node bounds, known factors, no censoring, trim and withholding | Ignore the bound, ignore the cap. Both failed. |
| Opt-out and containment | Subtract C. Containment or variance failed. |
| Missing stratum, missing followers, learner and summation errors | Catch only ValueError, omit a failed pair. Both failed the warning test. Unexpected errors propagate on the restored path. |
| One class | Treat a constant stratum as a failed pair. Longhand failed. |
| Workers and random learner | Fit the reverse direction again with seed 83. The call count failed. One and two workers agreed before mutation. |
| Other fits | No mutation specified. See exact comparison below. |
| Score verdict, summary, pickle, covariance APIs, Wald test, transforms and plots | Read the full SE for scores, use a linear slope for C. Both failed. |
| Labels and qualifiers | No mutation specified. The registry, opt-out, two folds and fallback have explicit assertions. |

The enumeration gave 0.190265067412 on both sides, a difference of about 1.2e-15, and 0.209375362 without centring. At 503 rows with three folds, seeds 10 and 11 gave C of −0.00253413136 and +0.00770791310. With 2,000 rows, ten folds and seed 335 the null law gave 0.0006691919066231 for the curve variance, 0.0006597020174553 for C and 0.0013288939240784 after correction. These match the independent review at its printed precision. The rare-arm probe at seed 335 gave C of 0.0010718187773858. See [probes2.log](tmp/probes2.log).

## Bit-for-bit comparison

[bits.py](tmp/bits.py) loaded each tree separately and compared hexadecimal floats for estimates, standard errors and both interval endpoints. All 11 matched across two static levels and their contrast, a dynamic rule, a stochastic policy, the X332 learned point rule with two comparators and both contrasts, and the opt-out regimen. The default learned estimate also matched the baseline. The curve bytes and serialized score fields matched for both learned settings. See [bit.log](tmp/bit.log).


## Files changed

All paths are relative to `tmle/`. In the mixed files, the learned-family reason in `_support.py`, the two label assertions in the existing fit tests and the experimental wording in the docs also belong with the label.

### Label-only files

* `src/cleverly/_support_families/_exempt.py`, `src/cleverly/_support_families/_ltmle.py`, `src/cleverly/_support_rows.py`
* `tests/end_of_study_targets.py`, `tests/studies/support_cases.py`
* Under `tests/unit/`, `test_learned_regimen_ltmle_design.py`, `test_learned_regimen_three_node_design.py`, `test_learned_regimen_three_node_adaptive_design.py`, `test_measured_target_inventory.py`, `test_measured_targets.py`, `test_support_rows.py`
* `docs/user-guide/capabilities.md`

### Library, shared edits and tests

* Under `src/cleverly/`, `inference/fold_covariance.py` shares pair errors and converts moves, `_support.py` handles the declaration, fallback qualifier and family reason. `estimators/_nuisance.py`, `estimators/tmle.py` and `interventions/_rule_learners.py` use the moved errors. `estimators/_point_summary.py` shares the note.
* Under `src/cleverly/longitudinal/`, `learned.py` adds the declaration, uncentred curve, complement fits and fallback. `_memory_guard.py` counts pair workers. `_summary.py` prints the shared note.
* **Shared** `longitudinal/estimator.py` imports the qualifier resolver, passes scaled folds to the level builder, resolves a failed pair at the score verdict, forwards the two mechanism learners and reads the curve SE for frequency refits.
* **Shared** `longitudinal/sequential.py` imports FoldTransfer and documents and adds the optional RegimenFit field. **Shared** `interventions/learned.py` changes the pair error imports. No edits to `inference/influence.py`, `inference/results.py`, `_summary/_estimates.py` or `longitudinal/hazard.py`.
* Under `tests/unit/`, `test_longitudinal_learned_regimen.py` and `test_longitudinal_learned_regimen_k.py` retain the old curve checks, check total variance separately and pin the current label. The shared `test_learned_rule_fold_covariance_sites.py` changes only the explanation for the existing builder entry. Its contrast call cannot have a learned regimen. `test_learned_regimen_fold_covariance.py` adds the new witnesses. `tests/tiers.py` assigns them to the existing once tier.
* The existing `tests/unit/test_learned_regimen_ltmle_harness.py` and `tests/unit/test_learned_regimen_three_node_harness.py` used the full SE to check reconstructed curve variance. They now test both quantities at 1e-10. The two-node validation-row mutation deliberately breaks independence and the correction inflates its SE. I preserved the original two-SE optimism assertion on an explicit opt-out fit and checked the default against its curve and C. The three-node test keeps the original total-SE assertion as well.
* `tests/docs_map.py` links the provisional page to its longitudinal area. The static orphan-page checks caught this missing entry.
* Under `tests/studies/`, `_learned_regimen_law.py` and `_learned_regimen_k3_law.py` separate the two variance checks and `learned_regimen_fold_covariance.py` declares the provisional study. Under `tests/diagnostics/x335_fold_covariance/`, `run.py` and `standing.py` implement the two drivers. `tests/canonical/recorded-before.md` records all three standing studies.

### Documentation

* Under `docs/technical-reference/`, `longitudinal-tmle.md`, `inference.md`, `cv-tmle.md`, `nuisance-learners.md`, `scope-and-refusals.md`, `index.md`, `evidence.md`, `learned-regimen-fold-covariance.md`, `method-evidence/validation-grid.md` and the three `method-evidence/learned-regimen-ltmle*.md` pages.
* Under `docs/user-guide/`, `longitudinal-plans.md`, `longitudinal.md`, `reading-output.md` and `run-time-and-memory.md`. Also `docs/roadmap.md` and `docs/development/example-notebooks.md`.
* New measurements remain open for the design page, longitudinal plans, longitudinal theory and limits, the evidence index and grid, the three standing study limits and the F27 roadmap account. The notebook `docs/examples/two-decision-rules.ipynb` remains open for cells 0, 20–22, 29–30, the interval and the study discussion.

## Citation check before coding

|Plan location|Current place|Difference|
|---|---|---|
|Provenance and plan declaration, section 3.5|longitudinal/estimator.py, _provenance near 12150 and provenance.py, Provenance at 331|No declaration field. See open question.|
|learned 375–554, 722, 962|375–554, branch_plans 637, _learn_in_fold 748, fit_learned_regimen 962|722 is stitching|
|sequential 1186, 5255, 5271–5328, 5868|RegimenFit 1222, constant_target 5278, _finish_regimen_fit 5294, untargeted_recursion 5891, Mechanism lookup 522, fit_mechanism 1764|line shifts|
|estimator 1760, 6176, 8497, 11348|fingerprint 1766, level 6239, classify 8712, frequency SE 11596, boundary 12262|line shifts|
|X332 fold_covariance, influence, _support|fold_transfer 180, make_estimate 4876 folds 4901, declines 5902, resolved 5913, reason 2480|merged. Pair errors in estimators/_nuisance 4486–4519, note in estimators/_point_summary 945|
|_ltmle 440–600, _support_rows 614|G47 and G47.three_node 459/502 and 910–911, 614|also level maps|
|end_of_study_targets 190/616, measured inventory 1009, measured targets 183/1065, support rows 196|same|support_cases constructs at 2707/2716/2725|
|learned regimen tests 732 and K 1035, three design tests|same, test_learned_regimen*design.py|study declarations also name rows|
|memory 411/2916, law readers 792/876|413/2918 and 2501, same readers|line shifts|
|sweep 4186, assessment 3272, summary|4186, validation/_learner_assessment 3279, longitudinal/_summary 1221|reported plugin SE|

## Verification and commands

I used the local environment with `PYTHONPATH` pointing at each tree's own source. [check.py](tmp/check.py) and [queue.py](tmp/queue.py) hold the commands. [The initial search](tmp/list) and [the additional search](tmp/extra) include the routes through the builder, named readers, memory guards and reviewed functions. Together they select 547 existing test files plus the new file in the changed tree. The base and changed runs used batches of four pytest workers, with at most one additional serial check. The final focused rerun uses two workers. I did not run the full suite.

| Command or check | Last line or outcome |
|---|---|
| `python ../plans/rows/X335/evidence/enumerate_identity.py` | E[FuFv] 0.190265067412, E[TuvTvu] 0.190265067412, difference about 1.2e-15, uncentred 0.209375362 |
| `python ../tmp/mutate.py` and `python ../tmp/worker.py` | 20 failed mutation witnesses and one failed reversed-pair witness. Restored worker and replicate checks passed. |
| `python ../tmp/bits.py base`, then `python ../tmp/bits.py tmle` and `python -P ../tmp/probes.py` | MATCH. Rare seed 335 corrected variance 0.007800409172240355 |
| Focused pytest on both learned fit tests, new test and three design tests, serial with worker check separate | 199 passed, 1 deselected, 2451 warnings |
| `python -m tests.diagnostics.x335_fold_covariance.run study ../tmp/smoke --smoke` | [25 cells](tmp/study2.log), 2 attempts per cell. N2 ended with 2 shown, no refusal, withholding or fallback |
| `python -m tests.diagnostics.x335_fold_covariance.run sizing ../tmp/smoke --smoke --cell U8` | [U8](tmp/sizing2.log), 2 attempts, 2 shown, provisional 8,000. The smoke estimate has no sizing interpretation |
| `python -m tests.diagnostics.x335_fold_covariance.standing ../tmp/standing --smoke` | [1 committed primary per study](tmp/standing.log). Absolute estimate movement 0, 1.22e-15 and 6.93e-11 respectively. Last SE 0.018510715307436032. These three draws cannot forecast gate changes |
| `CLEVERLY_TEST_TIER=static pytest -q -n 4 --dist loadgroup tests/unit` | Base 15 failed, 11,810 passed, 1 skipped. Final 15 failed, 11,831 passed, 1 skipped. [Identical failure IDs](tmp/staticsame.txt) |
| `pytest -q -n 4 --dist loadgroup <first search>` | Base 3,544 failed, 35,648 passed, 2,661 skipped, 2 xfailed, 2,971 errors. Changed 3,459 failed, 35,740 passed, 2,673 skipped, 2 xfailed, 2,935 errors. [Two new IDs](tmp/selectednew.txt) repaired in the two-node harness and retested |
| `pytest -q -n 4 --dist loadgroup --tb=short <remaining search>` | Base 20 failed, 17,973 passed, 2 skipped, 18 errors. Changed 21 failed, 18,027 passed, 2 skipped, 18 errors. [One new ID](tmp/extranew.txt) exposed an empty repeat tuple in the score-verdict helper. I guarded the lookup in the builder and retained the original projection test |
| `ruff check .` and `ruff format --check .` | All checks passed. 3,960 files already formatted on base, 3,965 on the changed tree |
| `python -m mypy --show-traceback` | Both stopped with the same internal AssertionError in mypy 1.19.1 at `validation/_density_checks.py:1096`. [Base](tmp/base2types.log), [changed](tmp/tmletypes.log) |
| `python -m mypy --config-file ../tmp/mypy.toml <edited source files>` | Both passed all 15 files with the crashing module's imports skipped |
| Offline Sphinx HTML using `Sphinx(..., confoverrides={"intersphinx_mapping": {}}, warningiserror=True)` | HTML generated. Strict build failed with [624 warnings](tmp/sphinx.log) for six external reference targets from Python, NumPy and scikit-learn. No inventories downloaded |
| Scoped docs-impact and prose checks, `ruff` and scoped `git diff --check` | Docs-impact PASS with [waivers](tmp/waivers.md). [Prose advisory output](tmp/prose3.log). Whitespace check clean |

### Lean checkout failures

The test banner counted 15,232 absent files on the changed tree. Missing artifacts, absent manifest keys, incomplete pilot rows and committed-file assertions account for the evidence and audit failures. Two static red-ledger tests need the continuous-time longitudinal rows. The additional batch has 25 failures or errors involving missing pilot and study data. [123 baseline-only failures](tmp/selectedold.txt) refer to the three learned-regimen studies whose draws are available in the changed checkout. I left the base worktree untouched. The [common first-batch IDs](tmp/selectedsame.txt) and [common extra IDs](tmp/extrasame.txt) include the exceptions below. Repeated short pytest error summaries can share an ID.

### Other baseline failures

* Thirteen CI scope cases could not run Bash in this Windows environment. Its output ends in `E_ACCESSDENIED`. They recur in the extra batch.
* Four hazard study designs return 4,000 in the calibrated-pilot sizing test against pins of 5,200, 4,400, 5,200 and 4,800. The pinned two-arm learned point contrast in `test_learned_rule_arms.py` produced −0.05383272177173052 on both trees. None of those expectations changed.


## Final rerun and checks left open

`python -m pytest -q -n 2 --dist loadgroup tests/unit/test_projection_deciding_outputs.py tests/unit/test_learned_regimen_fold_covariance.py tests/unit/test_learned_regimen_ltmle_harness.py tests/unit/test_learned_regimen_three_node_harness.py tests/unit/test_docs_map.py` ended with [107 passed, 5,234 warnings in 102.34s](tmp/final.log). The final [bit comparison](tmp/bit2.log) ended in MATCH. All changed-tree-only failures in the two search batches passed on rerun. I repeated the static tier and the affected files, not the entire multi-hour selection after the fixes.

No conclusion about coverage, calibration, forecasted verdicts or final draw counts follows from the smoke runs. The missing-data tests, full mypy check, external documentation links, notebook refresh and separate provenance representation remain unresolved.
