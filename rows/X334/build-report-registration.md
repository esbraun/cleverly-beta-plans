# X334 registration report

## Open questions

**Five checks pass on BASE and still fail here.** Four concern the pending policy collection. One concerns the correlated study’s support exemption. The two completed studies pass all 200 declared gates.

1. **Where should the correlated study’s exemption be recorded?** `test_support_rows.py::TestCases::test_every_registered_study_is_row_evidence_or_exempt` requires a support row or an entry in `src/cleverly/_support_families/_exempt.py`. The plan licenses no row and the task forbids edits under `src/`. I left both the registry check and the support code intact.
2. **How should the policy run account for seven omitted module hashes?** The historical manifest lacks eight required hashes. The reviewed module list adds `x334_gates.py` but still omits seven transitive dependencies. Removing the old ledger entries exposes this in `test_study_provenance.py`. Should the new run carry a separate provenance judgement for those imports? I did not supply unrecorded hashes or reinstate the old exemptions.
3. **How should the old policy bundle be checked while replacement files are pending?** The new declaration requires different roots, modules, `details.parquet` and `gates.csv`. The old bundle fails three checks in `test_method_evidence.py` for published hashes, subject identification and property recomputation. I left those checks active. The historical results remain identified as earlier results.

Run this from `tmle` with the worktree import paths set. The script and output list the missing modules and both pairs of roots.

```sh
python ../plans/rows/X334/evidence/registration/questions.py
```

**Policy handoff.** The single artifact destination is `tests/canonical/mtp_policy_variance/`. The single place for the new readings is **Replacement study** in `docs/technical-reference/method-evidence/mtp-policy-variance.md`, including its generated intervals block. No new policy number or verdict is published. The grid identifies the old run. The replay recognizes only the historical commit as pending. The publication script expects the incoming collection under `scratch/arrival/mtp-policy-variance/` and refuses a nonempty loss table. Loss accounting for a policy collection with failures remains unverified.

## Scope and inventory

BASE was `0a9a8bf6f3423a9887a63240b5f62c2244985708`. The completed collections identify `d14599928a623e604ed672e0abc268757b14a1b0`. I made no registered study draw, library or support edit, commit or push. BASE stayed clean. Existing tests used fixed examples and diagnostic fixtures.

All evidence below is in `plans/rows/X334/evidence/registration/`. `inventory.txt` holds the initial search and `footprint.txt` the expanded BASE file-and-line index. The main sites were as follows.

| Study | BASE sites |
| --- | --- |
| Correlated | `tests/studies/correlated_contrast_interval.py:64,78–79,380,457,495,558`, design test lines 97, 133–137, `test_method_evidence.py:6589`, `property_differential.py:116`, `clause-bindings.csv:2056–2065`, page line 5 and `inference.md:183`. No registered grid row. |
| Hazard | `canonical_hazard_time_varying_multinode.py:70–71`, study design test lines 1254–1262 and 1301, `band_rerun.py:190–193`, `asymmetric_audit.py:180`, both screens line 105, `recorded-before.md:199`, `provenance-revisions.md:69,323,1047`, page line 3 and grid line 209. |
| Policy | `canonical_mtp_policy_variance.py:171–172`, registration test lines 21 and 65–67, both screens line 173, `recorded-before.md:259`, `provenance-revisions.md:70,118–124,1056`, page line 3 and grid line 136. |
| Shared | `x334_fits.py:106–119,141`, `x334-declarations.md:5` and each canonical `regenerate.py:1`. |

## Definitions, reads and departures

Each `STUDY` supplies its record directly. The three entry points use the shard driver and collector. `streams.py` produced identical BASE and worktree SHA-256 digests for every cell definition and ordered seed assignment. `dry.py` passed index tokens through all three entry points and the actual collector, replacing fitting and filesystem writes in memory.

| Study | Draw and resampling roots | Sets | Shards | Ordered keys | Verdicts |
| --- | --- | ---: | ---: | ---: | --- |
| Correlated | 33419501, 33419502 | 18 | 8 | 88,000 | 107/107 |
| Hazard | 33419503, 33419504 | 13 | 32 | 45,600 | 93/93 |
| Policy | 33419505, 33419506 | 29 | 128 | 82,400 | Pending |

Neither completed collection lost a fit. Seven `empty_side` intervals were withheld and counted as misses. The thin-tilt coverage was 0.9711 with a 99% interval of 0.9679–0.9741. It cleared the ceiling but was above nominal.

| Hazard contrast at visit three | Flagged | Reported coverage | Supported coverage | Supported fits | Mean SE factor (limit) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rule vs never | 63% | .984 | .961 | 5,768 | 1.387 (1.50) |
| Policy vs never | 44% | .982 | .973 | 8,697 | 1.243 (1.35) |
| Cross-fitted policy vs never | 48% | .987 | .979 | 8,142 | 1.268 (1.40) |

The band covered .947 overall and .946 on 5,663 supported bands. Always vs never covered .94577 at 2,000 subjects. Eight former hazard checks fail on the reported intervals. The calibration checks read the unadjusted intervals. Flagged contrasts remain experimental with no calibrated length claim. The 1.3 limits remain in force.

- The historical policy screen and sizing pilot still need diagnostic entropy `2026500501`. Using the new analysis root changed the sizing calculation from 3,600 to 4,000 and the projected product from about .9599 to .96336. I isolated the original diagnostic stream and left the declared counts and registered roots unchanged.
- Two historical hazard replicate files named by the raw manifest, `old-replicates.parquet` and `old-property-replicates.parquet`, were unavailable. For the former pointwise joint control, simultaneous success requires all nine contrasts to cover. Their joint upper bound already clears the negative control. This establishes the decision. The exact historical all-member count remains unavailable.
- The lean checkout required scoped official writers. Other subjects’ rows were retained. All 2,574 unrelated binding witnesses matched in order. The hazard coverage-resolution clause retains its documented fixed-size reason. Policy screens and witnesses still describe its earlier files.
- I confirmed the row mutations after the first compaction and repeated the changed checks after repairs. I used the large-list exception for BASE comparisons. The five unresolved checks above and the unavailable docs build prevent a clean sign-off.

## Mutation results

Each registration control changed one committed row in memory. Each comparison passed, raised an assertion on the mutation and passed after restoration. Both completed replays also rejected a flipped published verdict.

| Reading | Mutation |
| --- | --- |
| Reported coverage | Flip `primary_rule.shown` |
| Length | Multiply one `multinode_rule.reported` SE by 100,000 |
| Supported subset | Change one supported `multinode_rule` label to experimental |
| Flag share | Flip `none_hidden.flag` |
| Parts | Flip `half_hidden.parts` |

`section4.py` exercised one mutation per section 4 witness. Each row below passed, failed at the named assertion under mutation, and passed again after restoration. This was not an exhaustive injection of every variant listed in the plan.

| Test | In-memory mutation | Result |
| --- | --- | --- |
| T1 scale identity | Read MOVER for the tilt | Red, restored |
| T2 both faults | Read MOVER for both odds ratios | Red, restored |
| T3 indexed rows | Compare positions alone | Red, restored |
| T4 options | Drop stopping margin | Red, restored |
| T5 endpoints | Lose added variance at an end | Red, restored |
| T6 inversion | Ignore the tested null | Red, restored |
| T7 sign | Reverse skew direction | Red, restored |
| T8 choice | Drop the correlation branch | Red, restored |
| T9 no gap | Reuse prior support when policies agree | Red, restored |
| T10 live choice | Cache the previous components | Red, restored |
| T11 cancellation | Sum plain residual squares | Red, restored |
| T12 bands | Use curve-only covariance diagonal | Red, restored |
| T13 supplements | Add both parts | Red, restored |
| T14 flag | Drop the part and keep the flag | Red, restored |

## Bit comparison and file sizes

`independent.py` used the raw fits without study or library imports. Its decision differences were empty for 107 and 93 gates. Both `gates.csv` files stayed byte-identical. All 63 correlated and 220 hazard supplementary rows matched bit for bit before and after compaction. The retained numeric projections matched exactly. `readings.py` verified the printed highlights directly from BASE.

Local recomputation against the collected CSVs differed in 11 correlated values and 15 upper limits by at most 1.11e-16, and 32 hazard upper limits by at most 1.39e-17. No printed reading or verdict moved. Hazard summary serialization changed from 7,054 to 7,070 bytes with equal numeric values. The original run metadata and source hashes stayed intact.

| File | BASE bytes | Registered bytes |
| --- | ---: | ---: |
| Correlated details | 6,436,306 | 239,495 |
| Correlated replicates | 11,898,564 | 192,792 |
| Correlated property replicates | Absent | 4,104,704 |
| Hazard details | 24,552,103 | 5,407,694 |
| Hazard replicates | 2,880,102 | 2,879,068 |
| Hazard property replicates | 9,251,124 | 9,251,124 |

I removed repeated fit fields, unused interval endpoints, raw variance terms, reason and scale copies, unused paired-control fields and duplicate primary counts. The retained indicators, errors, SEs and keyed fit tables supply the readings. `bits.txt` lists columns and `register.txt` lists table sizes. Both empty loss files were 21 bytes. Hazard also dropped the superseded performance and property tables of 7,646 and 28,659 bytes and the stale 1,918-byte execution log. I did not fabricate a replacement log. The specification identifies the runner branches as the source for dropped inputs. I did not inspect those branches.

## Files and shared tests

`changed.txt` lists all 55 library paths and their status. The changes comprise the following files, relative to `tmle`.

- `docs/technical-reference/` contains edits to `index.md`, `inference.md`, the three study pages, `method-evidence/index.md` and `method-evidence/validation-grid.md`.
- `tests/canonical/` contains the three regeneration scripts, both completed manifests and compact tables, correlated summary, equivalence, properties and performance tables, the deletions above, both audit screens, `clause-bindings.csv`, `property_differential.py`, `recorded-before.md` and `provenance-revisions.md`.
- `tests/studies/` contains the three study modules, hazard and policy property modules, `x334-declarations.md`, `x334_driver.py`, `x334_fits.py`, `x334_gates.py` and the evidence modules `asymmetric_audit.py`, `band_rerun.py`, `descriptions.py`, `document.py`, `interval_audit.py`, `registry.py` and `seeds.py`.
- `tests/tiers.py` schedules the new `tests/unit/test_x334_registration.py`. The correlated design test keeps the historical pilot cells and checks the lost-fit tail directly. The hazard design test checks the actual stream and requires complete provenance. The policy registration test replaces four fixed historical tuples with independent coverage and Wilson/Newcombe calculations from the artifacts.
- Shared `tests/unit/test_method_evidence.py` now checks the correlated endpoints and the two paired tail indicators on each fit. It removes the study from the uncommitted list. Existing two-cell pairs keep their role checks. The band audit pin follows the hazard manifest. No acceptance threshold changed.

## Commands and remaining limits

`checks.txt` records the exact pytest arguments, environment selections, last lines and failure IDs. Runs used Python 3.13, worktree-specific imports, disabled bytecode, fresh temporary directories and serial pytest. Counts overlap across reruns.

| Command or selection | Last result |
| --- | --- |
| `python -m ruff check .` | All checks passed |
| `python -m ruff format --check .` | 4,104 files already formatted |
| `python -m mypy` | Success, 415 source files |
| `CLEVERLY_TEST_TIER=static python -m pytest tests/unit` | 12,277 passed, 17 failed, 1 skipped. BASE reproduced 15. Matrix and obsolete hook repaired and retested. |
| Design, registration and provenance | 425 passed, 4 failed, 4 skipped. BASE passed the four failures. |
| Three-slug evidence and audits | 168 passed, 8 failed, 45 skipped. BASE selection 6 passed, 1 skipped. |
| Combined repair run | 597 passed, 4 policy failures, 50 skipped |
| Nearest files, memory guards and reviewed functions | 5,410 passed, 37 failed, 3 skipped. BASE reproduced 36. |
| Post-compaction checks including binding witnesses and band plan | 289 passed, 4 failed, 50 skipped. Fixed the primary mutation fixture’s table selection. |
| Final registration file | 7 passed, 1 pending policy skip |
| Final ledgers, pages and provenance | 902 passed, 1 pending policy provenance failure |
| `python -m tests.canonical.property_differential --bindings DIR --subjects …` and scoped writer | Correlated 10/10 bound, hazard 19/20 bound, 2,603 total witnesses |
| `python -m tests.prose --path FILE` | All seven edited pages scanned. Long-sentence advisories remain. |
| `python -m sphinx -W --keep-going -q -b html docs ../tmp/site-final` | Could not import extension `myst_nb` |

The search found 1,348 candidate test files, including common helper names. `selection.py`, `candidates.txt`, `nearest.txt`, `selected.txt` and `checks.txt` distinguish search hits from actual runs. I excluded unrelated study draws, paired-sample draws and the published-seed draw test. The dry checks verified assignments without fitting. No new estimator guard or fitting path was introduced. The route tests included strata, clusters, weights, missing outcomes, saved fits, bootstrap and replay witnesses. I did not run a full option-by-path Cartesian product or either full suite.

**BASE failures unrelated to absent data** included 13 Bash checks, 31 fold-average fixtures refused by the fold minimum and the hazard golden-fit discrepancy. **Missing data** blocked two continuous-time ledger checks on `continuous_time_longitudinal/longitudinal-rows.csv.gz`, two size checks on `longitudinal_sdr/replicates.parquet` and two support cases on `ctmle_sequences/r_folds.csv.gz`, all under `tests/canonical/`. Three external pilot projections lacked their diagnostic tables. Torch, sysconf and glibc-specific memory checks skipped. The offline environment could not build HTML. No replacement policy result was inferred.
