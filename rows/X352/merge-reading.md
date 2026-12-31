VERDICT: clear — 0 blockers, 0 majors, 0 minors

## Findings

I found no defect introduced by joining the two parents. `git show aa07f609` identifies the merge itself, with X352 at `f5f31e6d12` first and main at `d876936250` second. The combined diff has two code hunks and one documentation hunk. No merge fix is indicated. The verdict covers the join, with the test limits below.

## What held

- **The two records use different scales.** In `src/cleverly/inference/results.py:1432–1449,1736–1780`, the policy gradient includes the outer slope. The policy bound, largest variance and exact term scale by its square. The incidence weights stay on the reported scale, so the later sum reads the original first-failure movements. Log and logit agreed between immediate and deferred mapping on a single split, including after reload. On an estimate carrying both records, a deliberately positive bound of 0.04 became 0.206612 and 0.658838 respectively. Refusing inference cleared the addition and flag, retained the leaves and kept the interval inaccessible. Restoring the status restored the addition. See `inference/influence.py:2987–3050` and `both.py`.
- **Status and variance survived the join.** The signed slope moved the influence, first-order and omitted curves and the score offset. The absolute slope moved omission error. Centring masses, ratio and reach stayed fixed. Cluster codes were required, a failed jackknife retained the failed index and reason, and a clustered incidence total stayed withheld. The repeated-fit path maps each draw before pooling (`results.py:1909–1930`). The median retained its split variance source and skew reference. Incidence support belongs to individual draws, so the withheld median had no leaves. Reloading gave the same decisions.
- **The final replacement rebuilds support.** At `results.py:1755–1779`, leverage is scaled before the median variance override. A live policy record activates skew and recomputes the flag from the mapped bound. Otherwise the input reason is inherited. The unspecified-contrast hint survives only without components. The incidence copy changes none of these choices.
- **One numerical difference was expected.** For a log-transformed hazard total, the diagnostic lower limit changed from 0.9999644028749549 on main to 0.9999644011600659. The shared-row skew rule was active even though the bound was zero. Both fits reported `constant_node_plugin`. Bypassing only `policy_contrast` in the scratch control restored main's bytes, before and after reload.
- **Parent comparisons passed.** Six fits matched main without intervention — declared-probability log-ratio projection and score, weighted clustered LTMLE and SDR coefficients, and ordinary and clustered competing-risk fits. The hazard control made seven. One development sample from each of 27 policy laws matched X352 on all 50 readings, including the scored controls. `fits.py` and `compare.py` compare SHA-256 digests of binary64 values including curves, variances, limits and available test results, plus statuses, support labels and flags. The comparison covers numerical outputs. I did not compare serialized object bytes.
- **Registration holds.** The runner, design test, page and archive are unchanged from X352. The archive hash matched. Rescoring passed all 171 checks across 44 gated readings. Six were descriptive. Independent exact 99% binomial limits and coverage fractions agreed for all 50 readings across 108,000 recorded keys and 200,000 rows. The smallest gated lower limit was 0.939908. `tilt_few` covered 3,083 of 3,168 shown bounds. Refits used development seeds 753011–753013 directly, without calling the study key generator. No reserved stream or seed was drawn.

## Changes without a textual conflict

Against base `145084bbcb`, both sides touched four source files, seven documentation pages, `tests/tiers.py` and `tests/canonical/recorded-before.md`. The multiset of nonblank lines equals the sum of the parents less the base in all 13. No unit test file was edited on both sides.

- `src/cleverly/estimators/tmle.py:10670–10724,12237–12268,12470–12486,12719–12763` forwards X392's inverse probabilities through the projection and stratum calls while retaining X352's fold and arm records. `inference/influence.py:2886–2893,5553–5590,6382–6424` keeps the serialization omissions, coefficient keywords and split fields. `longitudinal/estimator.py:3060–3087,12421,16894` uses the same contrast interface and attaches incidence support on fit and replay.
- `tests/unit/_inference_status_support.py:300–318` checks skew limits on the inference scale and maps them back. The serialization allowance at `tests/unit/test_serialization.py:624` and the tier entries at `tests/tiers.py:135,147,518` survive. The two warnings at `docs/user-guide/results-assessment.md:37–44` cover skew limits and withheld sums.
- Of 253 registered studies, 242 have matching grid rows and 11 are listed separately. X338 adds one grid row. The policy study keeps its own page and test. The ledger has 210 rows. All 15 X352 edits and main's three edits at lines 64, 149 and 242 match their respective parents, including all 18 manifest hashes.

## Parent behavior worth distinguishing

These reproduce before the merge and are outside the finding counts.

- `maps.py` shows that mapping an already pooled median at `results.py:1758–1768` rescales its variance but drops `_split_added` and `_split_withheld`. A positive control changed source from `split_hidden_variance` to `influence_curve` and lost its tilt refusal on both X352 and the merge. To preserve late-map provenance, carry both markers and the checked split's skew eligibility. The public draw-first path passed.
- Calling `transform_estimate` twice violates its untransformed-input condition at `results.py:1660–1665`. Log then logit inflated variance by 5.279018 relative to logit alone on both versions. A guard against an existing transform would make this explicit. A second contrast through `_reported_curve` at line 2269 correctly undid the first slope and reproduced the direct curve exactly.
- `docs/user-guide/inference.md:254–256` still says transformed contrasts and ratios skip the check. Both parents contain that sentence. Qualifying it for derived inputs would reconcile it with lines 579–582.

## Commands and limits

Evidence is in `rows/X352/evidence/merge-reading/`. Scripts ran from the indicated checkout with its own imports verified. Pytest used one worker, `-p no:cacheprovider` and a fresh `--basetemp` under `tmp` per batch.

| Command or selection | Last line or reconciled result |
| --- | --- |
| `python join.py`, `python registry_check.py` | 242 grid rows, registry and tier checks passed |
| `python fits.py` and `python maps.py` in each tree, then `python compare.py` and `python both.py` on the merge | 27/27 X352 samples identical, all main controls matched, both-record checks done |
| `python archive.py` | 108000 sample keys, 200000 reads, all 50 coverage fractions and exact 99% limits OK |
| `pytest` on 17 changed modules, reconciled by node in `cases.tsv` | 1,088 passed, 1 xfailed, 13 failed, 6 setup errors, 12 unresolved |
| Supplemental status, flag, covariance, cluster, omission and skew tests | 626 distinct passes after isolation |
| `pytest tests/unit/test_documentation_runtime.py -k population-impact -m "slow or not slow"` | 10 passed, 337 deselected |
| `CLEVERLY_TEST_TIER=static pytest -q tests/unit --ignore=tests/unit/test_method_evidence.py` | 15 failed, 12368 passed, 1 skipped |
| `ruff check --no-cache .`, `ruff format --check --no-cache .` | All checks passed! 4132 files already formatted |
| `python tools/plans_check.py` in plans | 0 errors, 5 warnings for unavailable commits in `archive/INDEX.md` |

The 19 changed-test failures and errors comprise 13 missing-artifact cases verified against sparse checkout entries and six Unix-only `resource` imports. Static reproduced the known 13 Bash failures in `test_ci_scope_sites.py` and two in `test_red_cell_ledger.py`. I left `test_method_evidence.py` and installation-dependent checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py` to CI.

Some combined runs exceeded the memory target before I stopped them. A test also started two child workers while another batch ran, briefly exceeding three Python processes. I split the runs and capped subsequent heavy retries at 680 MiB. For two import-related retries, `warm.py` batched a density calculation to populate the ordinary quadrature cache before pytest. Eleven `good_pilot` cases in `test_msm_cumulative_bound_design.py:642–752` remain unverified. The fixture exceeded the cap on the merge and main and is absent from X352. The `competing_200` case at `test_working_model_few_events_design.py:530` also exhausted the limit. Both parents reached the cap before usable tracebacks. None of these establishes a merge regression.

All three library worktrees remained clean. No library changes, commits or pushes.
