# X334: results so far and how the three studies are registered

2026-12-31. The declared runs at cleverly-tmle `d1459992` ([brief](studies/runner-brief.md), [design check](design-review-3.md)). No fit was lost.

| study | fits | gates | verdict |
| --- | ---: | ---: | --- |
| `correlated-contrast-interval` | 88,000 | 107 of 107 | passes |
| `hazard-time-varying-multinode` | 45,600 | 93 of 93 | passes |
| `mtp-policy-variance` | 82,400 | 130 of 130 | passes |

What a reader needs to know from the hazard study, on 15,600 fits each:

| contrast at the third visit | flagged | reported interval covers | the fits that read `supported` cover | reported over unadjusted SE (limit) |
| --- | ---: | ---: | ---: | ---: |
| `rule vs never` | 63% | .984 | .961 | 1.387 (1.50) |
| `policy vs never` | 44% | .982 | .973 | 1.243 (1.35) |
| `policy vs never`, cross-fitted | 48% | .987 | .979 | 1.268 (1.40) |

The band covers .947, and .946 where it reads `supported` (5,663 bands).

For `thin_tilt` the 99% interval of the coverage is .9679 to .9741, under the ceiling of .98 and over .95: the interval is somewhat too long there.

From the study of modified treatment policies, contrast with natural treatment:

| cell | fits | flagged | reported interval covers | the unflagged or `supported` fits cover | reported over unadjusted SE (limit) |
| --- | ---: | ---: | ---: | ---: | ---: |
| pricing, five visits, LTMLE | 6,000 | 46% | .996 | .993 (unflagged) | 1.239 (1.35) |
| pricing, five visits, SDR | 6,000 | 46% | .997 | .993 (`supported`) | 1.239 (1.35) |
| four boundaries, LTMLE | 3,600 | 0.5% | .970 | .970 (`supported`) | 1.002 (1.10) |
| four boundaries, SDR | 3,600 | 0.5% | .974 | .973 (`supported`) | 1.002 (1.10) |

With five visits the reported interval is far too long: it covers over .99 even where nothing is flagged, because the interval without the added variance already covers .982 there. The policy-weighted standard error is 1.14 (LTMLE) and 1.11 (SDR) times the SD. The page says so. With two visits nothing is flagged, and the interval covers .946 and .948.

## The registration build

**Base:** cleverly-tmle `0a9a8bf6f3423a9887a63240b5f62c2244985708` (on origin under `claude/project-thread-8cr0rq`). It is `codex/x334` at `265cd6cf`, the study commit `d1459992`, and the collected outputs of the two studies, as the driver wrote them, in `tests/canonical/hazard_time_varying_multinode/` and `tests/canonical/correlated_contrast_interval/`. The files of the third study are in the next commits on the same branch, up to `825d8f39237e0b2ce7b326072dadcfa2ac43cdd4`, in `tests/canonical/mtp_policy_variance/`. That range also holds a repair of `test_fold_average_record.py`, which main's refusal of three folds had turned red.

1. **One definition of each study.** The two reruns replace the committed runs. `STUDY` in each study module carries the new roots (33419501 to 33419506), counts and module list, the draw seeds are those of `x334_fits.Cell.seed`, and `RECORDS` no longer patches a second record. The old seeds, the old runner of `correlated_contrast_interval` and code that only the old runs used go. `regenerate.py` of each study starts the declared driver, with shards and collection. The declarations stay readable, as a record of what was fixed before the draws.
2. **Verdicts are recomputed from the committed rows.** The fast suite recomputes every gate of `gates.csv`, the new rows included, from the committed fits, and fails on a changed verdict. A control shows for the reported coverage, the length, the `supported` subset, the flag share and the parts that a wrong row turns the test red.
3. **Files stay small.** `details.parquet` of the hazard study is 24.5 MB. Keep the columns and cells that a gate or a printed reading uses, and nothing twice. Say what was dropped. The dropped parts stay on the runner branches.
4. **Accounting files.** A study without a lost fit has no failure files. Write the summary and equivalence files as every registered study has them.
5. **The pages.** Each method page states the new run, with the numbers above and the old verdict on the reported interval beside the new one. It says that a flagged contrast reads `experimental` and is too long on average, that no calibrated length is claimed for it, and that the gates on SE over SD read the interval without the added variance. The hazard page says that `always vs never` covers about .945 at 2,000 subjects. The limits that Eric accepted for the factor 1.3 stay. The new study gets its page or section and its row in the grid.
6. **Ledgers.** The rows of the two reruns in `recorded-before.md` and `provenance-revisions.md` go, with the note "needs a new run" on the pages. The screens and audits that read the committed rows (`interval-audit-screen.csv`, `asymmetric-audit-screen.csv`, `clause-bindings.csv`) are written again by their own tools.
7. **Nothing else moves.** No gate, limit, seed, count, label or support row, and no result. A test that fails because it holds a number of the old run takes the new number from the artifacts, and the report lists each one.

Checks: ruff, mypy, the static tier, `test_method_evidence.py` for the three slugs, `test_study_provenance.py`, the design and registration tests of the three studies, and the docs build.
