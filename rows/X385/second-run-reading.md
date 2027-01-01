VERDICT: not clear — 1. Third run clear (0 blockers, 0 majors, 2 minors). 2. Second run not clear (0 blockers, 2 majors, 1 minor).

Plans `f567a582` includes `86a97c60` and driver `26ad463f`. BASE is `edd7cb45`. Review paths below start in `rows/X385/evidence-review/`, driver paths in `rows/X385/replay/`.

## 1. Third run

**The ruling holds.** `withheld-draws/README.md:38-43` exempts an unchanged earlier refusal only absent another hit. It explicitly stops a collision. Draws 354 and 131 change status, so the stop was right. `third-run/README.md:7-11` adds a narrow exception after review. Count the hit once in each reading, even though BASE also withheld the interval. This measures sensitivity, not incremental user loss. Disclose any turn due solely to overlap. Neither reading alone closes a gate (`sampled-gates/README.md:9-12`).

- `third-run/off.py:15-42` reproduced every flagged line and sample seed. Optimal regret had 8 shown and 4 also hidden among 8,000 draws. Fold covariance had 43 and 22 among 11,200. Its output matches in 100-index blocks. All 26 refusals named the same estimate as on screen and gave `separated_score_plugin`. The script checks seeds and the first refusal, without comparing later unread rows.
- `third-run/gates.py:22-49` reproduced 9/9 closed for regret and 9/48 closed for fold, with 39 awaiting step 2. No regret gate had a flag. The five simulations give no exact fold verdict.
- Independent counts from committed property rows and screen IDs use one-sided 99% flag bounds and two-sided 99% Clopper–Pearson coverage limits.
- Regret `regret_coverage/covariates_2__value` had 0/400 flags, k=92. From 7,657/8,000, misses give 7,565/8,000 [.93876,.95195]. Omitting gives 7,565 to 7,657 of 7,908, outer limits [.95038,.97312]. Both pass [.92,.98].
- Fold `contrast_calls/constant_effect__none` had 4/400, k=2,874. From 93,045/100,000, misses give 90,171/100,000, lower .89926. Omission gives at worst 90,171/97,126, lower .92624. Only omission clears .92.

**Minor 1.** `third-run/fold_extend.py:45-51,126` and `extend.py:150-177`. Planted hit alone matched on key, seed, flag true, hits, bands and seeds. Earlier alone matched on key, seed, flag false, empty hits, earlier tuple and seeds. A hit elsewhere plus refusal matched with flag true. On the same estimate the driver stops without a record. The wrapper saves key, seed and flag true, but `both` truncates `ey_learned_rule[learned rule]` to `rule]`. Hits, refusal details and observed seeds are absent. An unrelated RuntimeError containing the marker also passes. Catch a dedicated collision exception carrying the complete record.

**Minor 2.** `withheld-draws/withheld.py:29-36,53-58`, `worker.py:230-254`, `replay.py:169-195`. No observed X385 hit passed as unaffected. Both studies fit before reading. A changed status stops, a separate hit stays flagged, and identical older refusals can pass even for `out_of_range_plugin`, consistent with rule 8. But changing only the off error to “a non-finite estimate or corrupt input” also passed. Match the actual L4 guard prefix for these readers and add this negative test. Neither synthetic error appeared in the screens.

## 2. Second run

**Major 1.** `second-run/README.md:29-37` incorrectly says no user loses an interval. All 11 rule-off reads show `unmeasured_estimand_plugin`, supplies inference true, Student t with 8 df. BASE `src/cleverly/_inference_status.py:1849-1879` calls this experimental. The build hides 11 real intervals, ten covering. Always versus never stays at 955/1,000.

| Ten-cluster adaptive mean | Covered | 99% lower | Floor .90 |
| --- | ---: | ---: | --- |
| Committed and BASE | 933/1,000 | .909995 | pass |
| Build, misses | 923/1,000 | .898707 | fail |
| Build, omitted | 923/989 | .910154 | pass |

The same 11 IDs occur in shards and fits. Even 924 gives .899830, while 925 gives .900955. All four other gates pass. The stop and full comparison follow `rows/X385/plan.md:254-260`. Omission answers the conditional question. It cannot rescue the registered miss reading. Under `guide/studies.md:250-256,288-302` a paired failure warrants invalidation review. Correct the visibility claim, retain the historical result, withdraw the current pass and classify the affected gate for rerun or explicitly drop the withheld support claim. Publish both readings in `tests/canonical/recorded-before.md` and on the study page.

**Minor 1.** `second-run/README.md:29` and `floor_read.py:8` conflate fixed records with a fixed summary. Estimates and SEs match by ID. Omission changes mean SE/SD from .937866 to .941378. Recompute on survivors and say the bias and SE gates still pass.

**Major 2.** `second-run/README.md:7-15` fixed the extra look before the recorded results, after seeing 0/400. PR 3516 (`049d3f03`, merged `f2dcfe5a`) contains exactly lines 1–13, blob `93898611`, and unchanged `more.py`. PR 3517 (`04090939`) adds `more.jsonl`. Git cannot prove first viewing outside the repository.

- All 600 keys and seeds match in order, no flags or failures. EP `interval_calibration/misspecified_limit__declared` starts at 6,868/7,200. At 99%, k=83 gives 6,785/7,200 counting losses as misses and an omitted upper SE/SD limit 1.072974 above 1.07. At 99.5% the first look gives k=95 and 1.077233. At 600, k=64 gives 6,804/7,200 and omission intervals [.983068,1.024711] and [1.023262,1.063882]. Both clauses pass under the amendment.
- `sampled-gates/README.md:38-44,53` and `rows/X385/plan.md:253-255` require full extension or unresolved with price. Splitting error does not authorize a selective extra look. Keep the amended result as sensitivity only. The original verdict is unresolved, priced at 107.31 CPU-hours for 6,800 fits. Neither a partial extension nor choosing the favorable floor reading is an allowed way to close either gate.

## Commands and limits

From plans, one numerical thread, bytecode disabled. `D=rows/X385/evidence/second-run-reading`, `R=rows/X385/replay`. Evidence scripts checked the BASE import. Windows used an in-memory `fcntl` stub and a path-adjusted in-memory copy of `floor_read.py`.

- `git ls-tree 049d3f03 -- rows/X385/evidence-review/second-run/` ended with `428e68eb… more.py`. I verified the missing historical README by hashing the current prefix.
- `python D/read.py MODE` ran serially for each mode. Last lines below are shortened. Full results are in `D/*.out`.
- `off` matches optimal-regret-off.out True · `fold` same by block True · `gates` {'closed': 9} · `counts` 7657 7908 0.962829 0.973118 True
- `plants` other hit flagged True mixed pair stops True · `floor` 924,925 lower 0.89983 0.900955 · `ep` omit (1.0232616, 1.0638823)
- `seal` sealed shards, total draws, total flags 22 11000 32. All 25 shard hashes match their metadata. The three stopped floor shards are outside the reduction seal.
- With D and R on PYTHONPATH, plugin autoload off, `python -m pytest -p wincheck -p xdist.plugin -n 3 -p no:cacheprovider --basetemp=<fresh tmp directory> -q R/test_{earlier,withheld,diagnostic,sampled}.py` ended with `133 passed, 4 warnings in 15.34s`.
- `python tools/plans_check.py` — `plans-check: 0 error(s), 5 warning(s)`

I confirmed the selection of 548 draws including all 65 flags, without repeating the 548 fits. I drew no new keys and did not rerun the build, standalone band or checkpoint scripts, or test Linux locks. Installation-dependent `test_package_metadata.py`, `test_plotting_diagnostics.py`, `test_refute_checkpoint.py` and lean-checkout `test_method_evidence.py` remain for CI.
