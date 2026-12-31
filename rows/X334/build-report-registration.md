# X334 registration report

## Open question

**May the numerical support notes in `src/cleverly/_support_families/_mtp.py` and `_sdr.py` be refreshed separately?** The new results disagree with four `POLICY_NOTES` entries. The registration test fails on BASE and here. The only authorized source edit is the correlated-study exemption, so I left the notes, support rows and test intact. The related `TAIL_NOTES` also quote earlier results.

| Row | New SE / SD range | New normal coverage |
| --- | ---: | ---: |
| `G39.sdr.tau5` | 1.113–1.120 | .981–.982 |
| `G39.sdr.tau2` | 1.009–1.019 | .948–.954 |
| `G10.continuous` | 1.044–1.072 | .961–.970 |
| `G24.mtp.in_sample` | 1.042–1.084 | .964–.972 |

Reproduce from `tmle` with the worktree import paths set.

```sh
python ../plans/rows/X334/evidence/registration/policy-contract.py
python -m pytest -q tests/unit/test_mtp_policy_variance_registration.py::test_the_policy_notes_quote_the_committed_option_rows
```

**All 330 declared gates passed. No fit was lost.** The three earlier questions are resolved.

1. No support row cites `correlated-contrast-interval`. The only source file changed for the exemption is `src/cleverly/_support_families/_exempt.py`. The previously red `test_every_registered_study_is_row_evidence_or_exempt` and both related checks passed after this edit (3 passed). The plan’s `static_pair` cell used both choices, 3,638 skew-t and 362 MOVER. Other studies license TMLE and LTMLE. I qualified the experimental label to several treatment decisions because `inference/influence.py:2865–2879,2923–2929` and `_support.py:285–288` apply it through the flag. A single-decision addition alone does not set that flag.
2. The new policy manifest supplied `x334_gates.py` but still lacked seven transitive hashes. Following the completed-provenance procedure, I compared each blob at the clean study commit `d1459992` with `0eb23bc2` and the worktree. All seven were byte-identical. I added their SHA-256 values to the policy manifest, their paths to its declaration and the verification to `provenance-revisions.md`. The original hashes and runtime records stand. All 43 module names match and provenance tests pass.
3. The new collection replaces the old bundle. All nine published result hashes check out. The primary schema, 22 summary rows, 22 performance rows, 14 coverage controls, 94 property rows and generated tables reproduce. Equivalence is empty. No pending skip, historical execution log or empty loss file remains.

## Studies and readings

The first registration used `0a9a8bf6`. Completion used BASE `9b4f319dc1d740c7f41c80593e3d27f203e27251` and the merged worktree at `0eb23bc2`. All runs identify `d14599928a623e604ed672e0abc268757b14a1b0`. No registered sample was drawn, no tutorial was run or edited, and no commit or push was made. BASE stayed clean.

| Study | Draw / analysis roots | Sets | Shards | Fits | Passed |
| --- | --- | ---: | ---: | ---: | ---: |
| `correlated-contrast-interval` | 33419501 / 33419502 | 18 | 8 | 88,000 | 107/107 |
| `hazard-time-varying-multinode` | 33419503 / 33419504 | 13 | 32 | 45,600 | 93/93 |
| `mtp-policy-variance` | 33419505 / 33419506 | 29 | 128 | 82,400 | 130/130 |

Each driver reads its module’s `STUDY` directly. `streams.py` matched the original and registered seed digests. `dry.py` exercised the entry points and collector with index tokens. `policy-dry.py` repeated the 128-shard check against the arrival, with 3,840 shard files simulated in memory and all 82,400 ordered keys recovered.

**Correlated contrasts.** Seven withheld `empty_side` intervals counted as misses. `thin_tilt` covered .9711 with a 99% interval of .9679–.9741, below .98 but above nominal. The interval is somewhat too long.

**Hazard at visit three.** Each contrast used 15,600 fits.

| Contrast vs never | Flagged | Reported | Supported | Supported fits | Mean SE factor (limit) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rule | 63% | .984 | .961 | 5,768 | 1.387 (1.50) |
| Policy | 44% | .982 | .973 | 8,697 | 1.243 (1.35) |
| Cross-fitted policy | 48% | .987 | .979 | 8,142 | 1.268 (1.40) |

Band coverage was .947 overall and .946 on 5,663 supported bands. Always vs never covered .94577 at 2,000 subjects. Eight former checks fail on reported intervals.

**Policy contrasts with natural treatment.** Four former checks fail on the reported intervals. The five-visit SE-ratio lower limits are 1.363 and 1.328, above 1.25. Both coverage-floor controls also fail. All four current checks pass on the option normal interval without added variance. The Wald controls use the influence curve alone.

| Contrast | Flagged / fits | Reported | Selected coverage (fits) | Mean SE factor (limit) |
| --- | ---: | ---: | --- | ---: |
| Five visits, LTMLE | 2,743 / 6,000 (46%) | .996 | .993 unflagged (3,257) | 1.239 (1.35) |
| Five visits, SDR | 2,779 / 6,000 (46%) | .997 | .993 supported (3,221) | 1.239 (1.35) |
| Four boundaries, LTMLE | 19 / 3,600 (0.5%) | .970 | .970 supported (3,581) | 1.002 (1.10) |
| Four boundaries, SDR | 18 / 3,600 (0.5%) | .974 | .973 supported (3,582) | 1.002 (1.10) |

**At five visits the reported interval is far too long**, even without a flag. The unadjusted policy-weighted SE averages 1.143 and 1.113 times the empirical SD. The normal interval covers .98233 and .98117, or .98175 pooled. The asymmetric interval before adding variance covers .98467 for both. The flag further increases the SE. A flagged contrast reads `experimental` and is too long on average. No calibrated length is claimed. The 1.3 rule and its stated limitations stand. Five-visit pricing LTMLE is independently experimental under the study submodel.

**Difference from `registration.md`.** The four headline rows agree at the stated precision, including SDR .9965 rounded half up. The .982 figure describes pooled normal coverage. At two visits no fit is flagged, but .946 and .948 are normal coverage. Reported asymmetric coverage is .94778 and .95250. The page distinguishes these quantities. All four five-visit Wald twins now show a coverage gain over n = 5,000.

## Red and restore controls

Each row mutation passed initially, failed the comparison in memory and passed after restoration. Each replay also rejected a flipped published verdict. The policy flag share is descriptive. Its control checks the printed value without adding a gate.

| Reading | First registration | Policy, `pricing_sdr_tau5__ate__option` |
| --- | --- | --- |
| Reported coverage | Flip `primary_rule.shown` | Flip `shown` |
| Length | Scale `multinode_rule.reported` by 100,000 | Scale one flagged SE by 100,000 |
| Supported subset | Change a supported `multinode_rule` label | Change one supported label to experimental |
| Flag share | Flip `none_hidden.flag` | Flip `flag` |
| Parts | Flip `half_hidden.parts` | Flip one checked `parts` result |

`policy-roundtrip.py` also doubled an unflagged SE, observed publication reject it and restored it. The new checks read stored rows only. They introduce no estimator, bootstrap or option-dependent fitting path. Earlier route tests covered strata, clusters, weights, missing outcomes, saved fits, bootstrap and replay, without an exhaustive Cartesian product.

The earlier `section4.py` witnesses each passed, turned red and passed after restoration. One mutation was exercised per witness.

| Test | Mutation | Result |
| --- | --- | --- |
| T1 scale identity | Read MOVER for the tilt | Red, restored |
| T2 both faults | Use MOVER for both odds ratios | Red, restored |
| T3 indexed rows | Compare positions only | Red, restored |
| T4 options | Drop stopping margin | Red, restored |
| T5 endpoints | Lose added variance at one end | Red, restored |
| T6 inversion | Ignore the tested null | Red, restored |
| T7 sign | Reverse skew direction | Red, restored |
| T8 choice | Drop correlation branch | Red, restored |
| T9 no gap | Reuse prior support when policies agree | Red, restored |
| T10 live components | Cache previous components | Red, restored |
| T11 cancellation | Sum plain residual squares | Red, restored |
| T12 bands | Use curve-only covariance diagonal | Red, restored |
| T13 supplements | Add both parts | Red, restored |
| T14 flag | Drop the part and retain the flag | Red, restored |

## Bit comparison and files dropped

`independent.py` and `policy-independent.py` read raw fits without study or library imports. All 107, 93 and 130 decisions matched. All three `gates.csv` files remained byte-identical. The 63, 220 and 36 supplementary readings matched bit for bit. For policy, all 195 replay rows matched before and after writing. The ten contrast cells reproduced estimates, truths, SEs, coverage and tails from the compact files. No printed result moved through compaction.

Local recomputation against collection differed in 11 correlated values and 15 upper bounds by at most 1.11e-16 and 32 hazard upper bounds by at most 1.39e-17. No policy gate numeric difference was observed. Hazard summary serialization went from 7,054 to 7,070 bytes with equal numbers. Policy’s stale summary was replaced from the new primary fits, 8,019 to 8,053 bytes. The 665-byte empty equivalence file reproduced exactly.

| File | Collected bytes | Registered bytes |
| --- | ---: | ---: |
| Correlated details | 6,436,306 | 239,495 |
| Correlated replicates | 11,898,564 | 192,792 |
| Correlated property replicates | Absent | 4,104,704 |
| Hazard details | 24,552,103 | 5,407,694 |
| Hazard replicates | 2,880,102 | 2,879,068 |
| Hazard property replicates | 9,251,124 | 9,251,124 |
| Policy details | 2,900,607 | 96,731 |
| Policy replicates | 1,628,101 | 1,627,229 |
| Policy property replicates | 4,353,576 | 4,353,576 |

- Details dropped redundant fit data, raw variance terms, endpoints, reasons and scales. Policy dropped `T`, `applied`, `curve`, `estimate`, `truth`, `se`, `lower`, `upper`, `lo`, `hi`, `reason` and `scale`. Only flagged SEs need separate storage. Error and the opposite tail are reconstructed. Primary tables omit repeated requested and failed counts. `bits.txt` lists the correlated control columns split out or dropped.
- Each empty loss file was 21 bytes. Removed hazard and policy `old-performance-tests.csv` (7,646 and 8,806 bytes), `old-properties.csv` (28,659 and 48,280 bytes) and obsolete `run.log` (1,918 and 1,652 bytes). No substitute log was created.
- Both rerun manifests named two unavailable `old-` replicate files each. Policy former verdicts reproduce from the retained paired inputs. For the hazard pointwise joint control, all nine contrasts must cover for joint success. Their upper bound establishes the decision. The exact historical all-member count remains unavailable. Runner branches were not inspected. No collection with losses was available to verify end to end.

## Inventory, changes and departures

Evidence is under `plans/rows/X334/evidence/registration/`. `inventory.txt` and `footprint.txt` index the first search by file and line. `policy-before.txt` and `policy-after.txt` record the completion searches. The pending declaration at `x334-declarations.md:5`, skip at `test_x334_registration.py:33–38`, Fix-9 audit description at `asymmetric_audit.py:185`, screens at line 174, policy page at line 3 and grid at line 136 were addressed. The old ledger rows were already gone. The historical diagnostic seed `2026500501` stays isolated because changing it alters the pilot sizing from 3,600 to 4,000. Dated roadmap decisions retain their original readings with a link to the new study.

`changed.txt` lists the first 55 paths. `policy-changed.txt` lists the completion paths. The earlier phase changed the three studies and regeneration scripts, shared drivers, gates, registry, seeds, audit and page tools, the first two bundles, ledgers, pages, indexes and tier list. Shared `test_method_evidence.py` gained correlated endpoint, paired-tail and registration checks. Design tests verify seed assignments, loss handling and provenance. The policy registration test replaced four old tuples with independent Wilson/Newcombe calculations.

Completion updated the policy bundle, `canonical_mtp_policy_variance.py`, `x334_gates.py`, `x334-declarations.md`, `evidence/asymmetric_audit.py` and shared `test_x334_registration.py` to require the arrival and test the five readings. Documentation changes cover the policy page, grid, technical index, longitudinal reference, pricing and boundary citations and roadmap. No limit, law, seed, count, label or support row changed. No shared check was weakened.

Only the official scoped writers updated the screens and bindings. Each screen retained 251 other rows. Policy bound 17/17 clauses with 2,586 unrelated witnesses unchanged. Earlier correlated and hazard results were 10/10 and 19/20, with the documented fixed-size reason for hazard coverage resolution.

## Checks and remaining limits

`checks.txt` and `policy-checks.txt` give commands, selections and failure IDs. Python 3.13 used the appropriate tree’s `src` and root first, verified `cleverly.__file__`, disabled bytecode and ran serial pytest with fresh temporary directories. Counts overlap. The search found 370 candidate files this time, including generic names. I used the large-list rule, selected the nearest files and compared all failures on BASE. Neither full suite ran.

| Command or selection | Last result |
| --- | --- |
| `python -m ruff check .` | All checks passed |
| `python -m ruff format --check .` | 4,104 files already formatted |
| `python -m mypy` | Success, 415 source files |
| `CLEVERLY_TEST_TIER=static python -m pytest tests/unit` | 12,280 passed, 15 failed, 1 skipped |
| Three replays and mutation controls | 13 passed |
| Designs, registration and provenance | 421 passed, 1 failed, 3 skipped |
| Scoped screens, band plan and binding tests | 57 passed |
| Nearby files, memory guards and reviewed functions | 11,558 passed, 5 failed, 3 skipped before exemption |
| Exemption references in eight additional files | 10 passed |
| Final pages, links and registration | 8,679 passed, 1 failed |
| Same 21 failing cases on BASE | 20 failed, 1 passed |
| `python -m tests.prose --path FILE` | Seven pages scanned, long-sentence advice remains |
| `python -m tests.docs_impact --base HEAD --worktree` | PASS |
| `python -m tests.docs_impact --base 9b4f319d --worktree --body-file ../plans/rows/X334/evidence/registration/registration-body.md` | PASS |
| `python -m sphinx -W --keep-going -q -b html docs ../tmp/policy-site` | Both trees lack `myst_nb` |

The older draft body had stale waivers on both trees. Against BASE, `tests/tiers.py` routes to two development pages. The registration draft explains why adding a test to the existing once tier changes neither procedure nor strategy. No waiver was needed against HEAD.

**BASE failures.** Thirteen Bash scope checks and the support-note test fail on both trees. Six more fail on missing `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz`, `ctmle_sequences/r_folds.csv.gz` and `outcome_floor_targeting/property-replicates.parquet`, two per file. The lean checkout also prevented the full size check. External pilot projections, Torch, sysconf and glibc-specific checks skipped.

The earlier checks recorded the hazard golden-fit discrepancy, 31 fold-average failures and two missing `longitudinal_sdr/replicates.parquet` checks on the original BASE. The merged fold repair passed here. The earlier slug checks exposed three policy bundle failures. I verified their contracts directly with `policy-contract.py` and left `test_method_evidence.py` to CI as directed. I excluded registered draws and paired-sample draw checks.

The report and small scripts and outputs are in `plans/rows/X334/` and its registration evidence directory. After the exemption, every remaining observed test failure also failed on BASE. The support-note discrepancy and unavailable full documentation build prevent a clean sign-off.
