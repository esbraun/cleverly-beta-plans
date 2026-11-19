# X6 progress

One dated entry per step, newest last.

- 2026-11-13: row opened.
- 2026-11-13: scope check after X91 part G (#636): roadmap X6 parts (a) to (f) all remain open,
  so the row stays open (plans #596 claimed it).
- 2026-11-13: first look at (a), from `tests/studies/continuous_survival_pilot.csv.gz` (1,000
  draws per cell) at cleverly-tmle d25c4631. At t = 0.46 two different shortfalls appear:
  1. `cif[treated, cause2]` (truth 0.054, about 16 events per fit): rms(SE)/SD 0.984, so the
     variance estimate is nearly unbiased, but cv(SE) 0.30 and corr(estimate, SE) 0.57; misses
     are one-sided (low 0.096, high 0.025). A logit Wald interval lifts coverage 0.878 to 0.910
     (cloglog 0.911) at 1k and 0.926 to 0.937 at 4k. A transformation fixes part, not all.
  2. `cif[control, cause1]` (truth 0.134) and its risk difference: rms(SE)/SD 0.917 at 1k and
     0.951 at 4k, cv(SE) 0.16: the variance estimate itself is biased low and closes slowly with
     n; the logit scale barely helps (0.894 to 0.910). Candidate cause: heavy control-arm weights
     1/pi(0|L) dominating the early-time martingale term (propensity expit(X1 - X2 + X3)). The
     cross-fitted fit is worse than in sample (0.905 vs 0.940 SE ratio at 1k).
  Every early estimate is unbiased (rmse/SD 1.000). Oracle-SD coverage is 0.95 to 0.96.
- 2026-11-13: exploratory runs for (a) (260 draws default fit, 160 draws in three variants; seeds
  `SeedSequence((20261113, 6, r))`), files in `exploratory/`. The predictable-variation variance
  on the range-logit scale repairs the sparse-cell shortfall (treated cause 2 coverage 0.892 to
  0.954); max(IC, PV) widens gated rows 2% to 9% and is rejected. Plan rev 1 written (`plan.md`).
- 2026-11-13 21:00: Fix-3 thread: PR 2 (#637, head 7cd04de1) already covers ContinuousSurvivalTMLE.
  Risks take the range-logit interval automatically. Risk differences stay identity until Fix-3
  PR 3 (correlated MOVER). The interval-audit screen covered continuous-time-survival (10/10
  groups moved, largest coverage change 0.0079, no flips). For the plan: PR A's variance composes
  through std_error, and its study must read the shipped (logit) interval and, after PR 3, MOVER
  differences.
- 2026-11-13 22:21: release freeze on cleverly-tmle main for 0.2.5 (cut at 210fb8a); no cleverly-tmle merge until the coordinator lifts it. Plans PRs may merge.
- 2026-11-13 22:30: plan rev 2 written (planner thread). B1 diagnosed on 1,040 + 600 fresh draws
  (`exploratory/b1_*`): PV is exact at the true nuisances; its martingale term runs 4% to 11% low at
  the fitted hazards in the sparse cells, under the true Cox model as under selection, and true
  weights remove only a sixth. PV alone rejected; default candidate S (IC raised to max(IC, PV)
  where `variance_rel_sd` > 0.125) by the paired rule at R = 14,400 per gated cell; fallback IC with
  three floors. PR order C, A, B, D, F; E after X70 (b2).
- 2026-11-13 23:10: plan rev 3 written (planner thread) after review 2. Rev 2's paired rule cannot be
  sized (six cells pass with at most 0.83 at R = 50,000 even with exact predictions,
  `exploratory/rev3_sizing.out`); replaced by a per-row ship rule (harm: S nowhere demonstrably above
  the band where IC is not; benefit: S demonstrably reduces coverage error at one row), 0.997 or more
  for correct code at R = 3,600 per cell (the guide's at-target branch). Treated cause 2 settled from
  1,637 draws: S 0.927 against IC 0.898, a reduction, not a repair. Floors from the default's rows,
  per rule. N4: PR A stores the PV covariance and applies S to contrast/ratio/rmtl/rmst. V6 sharded by
  memory; about 175 CPU-h with margin.
- 2026-11-14: PR C implemented and reviewed (impl-review-c.md: fixed, re-reviewed); study continuous-survival-functionals declared at cleverly-tmle bd03c0eb after design review (design-review-c.md: D1 pilot sizing, D2, D5 fixed). Pilot brief pilot-runner-brief-c.md. Plan rev 4 (N5) in progress.
- 2026-11-14 00:30: plan rev 4 written (planner thread) after review 3 (N5). The 1,637 B1 fits,
  regenerated with per-draw IC and PV (`exploratory/r4_draws.py`, `r4_read.out`), show that S beats a
  width-matched IC by at most 0.010 of coverage at any first-quartile target (treated cause 2: S
  0.927, IC x 1.081 0.917, IC 0.898). PV beats its control by 0.020, but its level is biased low and
  it loses S >= IC. A skewness shift gains nothing. Decision: the default stays the IC; part (a1)
  ships the diagnosis and the floors; the correction stays open as X6 (a2), with (d)'s BCa reading
  as its next evidence.
- 2026-11-14: rev 5 (review 4). 8.1 states S versus IC with the supported-row numbers (lowest-covering rows lifted 0.7 to 1.4 points at 2.6 to 4.7% width; others +0.000 to 0.003). Both paths written so either answer is implementable: if S, rev 3's PV covariance, S on contrasts, T-a7 to T-a14, the regeneration and the ship rule at R = 3,600 (about 90 CPU-h); if IC, rev 4's private diagonal and floors at R = 1,200 (about 25 CPU-h). Floors label risks and RDs only; V6 moved to (a2); stale S text in 3.3 and 2.1.6 removed; Hall citation dropped; the (a2) roadmap entry cites committed readings. Awaiting Eric's S-or-IC decision.
- 2026-11-14 01:11: Eric chose the switched variance S as the default (decision card); PR A takes the plan's 'if S' path.
- 2026-11-14: PR C declared at cleverly-tmle 99c20c7f (pilot 3,200 draws, extended from 800 after plug-in 0.54; PRIMARY_REPLICATES 14,800 from cif[treated, cause2 @ 1.12]). Full run sent to the runner thread with runner-brief-c.md (about 34 CPU-h).
- 2026-11-14: PR A implemented on cleverly-tmle claude/x6-part-a (rebased on 99c20c7f), af25277d after impl-review-a.md (approve with fixes, all fixed) and design-review-a.md (changes required, all fixed). The variance study is sized from its pilot by the shared primary rule (at least 3,600, cap 7,200); pilot 1,000 draws per cell, not 500, because at 500 the rule's count swings past the cap on noise. About 89 CPU-h with margin. Merge condition: PR A does not merge before the continuous-survival-variance readings pass the ship rule and the regenerated continuous-time-survival rows, written under the switched default, are committed. If S fails the ship rule, the default reverts to "influence_curve" and the study's S rows are reported, not gated.
- 2026-11-14: design-review-a re-review: approve with fixes (brief edits, done). Accepted the 1,000-draw pilot. Open: the reviewer's sizing runs put the shared rule's count above the 7,200 cap in most runs where a few gated rows truly cover near 0.93, which the plan expects for S at the sparsest rows. A count above 7,200 stops the declaration; it then goes to Eric as a decision (raise the cap with its budget, about 92 CPU-h of primary at 12,000 per cell, or change which rows are gated), decided from the pilot before any primary run.
- 2026-11-14 07:20: variance pilot committed (claude/x6-part-a 789258e6, 5 x 1,000 at e6d5a70d). primary_count found no count up to 50,000: V2 (heavy weights) S covers control cause 1 @1.12 at 0.894 (SE ratio 0.88; IC 0.874), RD cause 1 @1.12 0.907, treated cause 2 @1.12 0.915. V3 DataError share 0.012 > 0.01. V1/V4/V7 worst coverage 0.929-0.941; the rule on those three gives 6,000 (with V3 10,800). V7 witness 0.45, no halving. Decision card to Eric: recommend V1, V4, V7 gated at 6,000, V2 and V3 reported and feeding the floors (about 68 CPU-h with margin).
- 2026-11-14: recommended split prepared on x6-part-a 37e2e767 (not pushed, waits for Eric): REPORTED_CELLS V2, V3 via StudyRecord.reported_scenarios; PRIMARY_REPLICATES 6,000; budget about 75 CPU-h with margin. Open: failure_bound is keyed by implementation, so V3's DataErrors (0.012) stay bounded at 0.01 and would likely fail the run; needs a per-scenario bound (framework change) or a separate reporting record. Pilot still owes extensions of V1 (one Q1 row, plug-in 0.88) and V4 (in-sample shortfall, likely needs pilot-diagnosis.md).
- 2026-11-14 10:10: continuous-survival-functionals declared run done (claude/project-thread-jceyf4 17cc4eb8, at 99c20c7f): all 25 gated rows pass (worst cif[treated, cause2 @ 1.12] coverage 0.919, SE ratio 0.96); calibration cell 0.945 / SE ratio 0.997, controls out of band (0.70, 0.85); 20/14,800 failed (bound 148). Checkpoints /root/.cache/cleverly/runs/continuous-survival-functionals/f7e9966bf0bb on the (ephemeral) runner. Assessment PR #657 merged 10:07Z (main 5c5ea65d). Next: registration, merge main, KINDS for restricted_horizons, PR C.
- 2026-11-14 15:08: PR C merged as #664 (main 926d6e34; Eric merged before its CI finished; main CI on fe2f8a59 checked). Registered continuous-survival-functionals; m3 window RESTRICTED_EVENT_SHARE (0.67, 0.85); D3 tau past last target or several horizons -> experimental; E-value on continuous risk ratios runs. Plots thread told (X100 part 3).
- 2026-11-14 15:12: Eric chose V1, V4, V7 gated (6,000) and V2, V3 reported. Implementer: exempt reported cells from the failure bound (framework), merge main into x6-part-a, sweep kind for the variance option, extension brief for V1 and V4.
- 2026-11-14 15:15: told Eric owners: heavy weights -> X6 (a2) (already scoped there with V6); 500-unit (1.2% DataError fits; coverage fine where fits succeed) has no owner yet, proposed X6 (a2) too, to be written into the roadmap entry with PR A unless Eric wants a Fix row.
- 2026-11-14 15:15: Eric: both reported cells (heavy weights, 500 units incl. its DataError robustness) are owned by X6 (a2). Written into the roadmap's (a2) entry in PR A.

## 2026-11-14 16:15Z: re-review 2 fixes; V1 failure bound refused

- Design re-review 2 approved the split (V1, V4, V7 gated at 6,000; V2, V3 reported under (a2)) and the extension brief (a312cc4). Extension of V1 and V4 to 2,000 draws sent to the pilot runner at cleverly-tmle 9512940b.
- Fixes on x6-part-a (local, unpushed until the runner's rows land): faf52d5b V3 no longer lowers MEASURED_N (stays 1,000; 500-unit fits experimental until (a2)); 7508b840 the pilot gate refuses when a gated cell's Jeffreys beta-binomial predicted chance of exceeding its failure bound at 6,000 is above 0.10; 8cf3de46 the reported-cell bound exemption is opt-in (`StudyRecord.reported_bounds_gate`, False only on this study).
- Committed pilot: V1 8/1,000 failures gives 0.276 (refused); V4 and V7 0.0003. After the extension V1 passes only with at most 13 of 2,000. The DataError (initial survival at the floor before the last target time) is a defect suspect; a diagnosis of the guard is running before pilot-diagnosis.md.

## 2026-11-14 16:40Z: V1 DataError diagnosed as an implementation defect

- All 8 V1 and the refitted V3 failures are the SURVIVAL_FLOOR guard (engine.py ~656), on the unit's counterfactual arm: the interaction Cox fit extrapolates the other arm's hazard to units with extreme X3 (fitted cumulative hazard 2.5 to 7 times the truth), so the fitted survival underflows to 1e-13 to 1e-33 before the last target.
- The clever covariate's quotient is a conditional risk in [0, sum of target weights] on the fitted product-limit model; the guard only protects a difference of cumulative sums that loses all digits. Not an estimator condition.
- Fix chosen (option b): compute the quotient by a non-negative backward recursion, drop the floor refusal. Result-determining: the pilot reruns at the fixed code (V1 and V4 at 2,000 draws), and both merged studies regenerate under S in PR A anyway (they lose 14/7,600 and 19/14,800 fits to the same guard). Rejected: truncating hazards (ad hoc bias), earlier V1 targets (dodges a code defect), counterfactual-only floor (unguarded digits).
- Check after the fix: V1 coverage of the treated-arm cause-2 rows, since the extrapolated counterfactual fits are badly wrong (805-type).

## 2026-11-14 17:30Z: stable conditional risk merged into x6-part-a; pilot rerun brief

- Extension (0a1e753f): V1 11/2,000 failures (predictive 0.025, passes), four confirmed departures at 6,000 (V1 treated cause 2 @0.52; V4 cause-1 difference, control cause 1, treated cause 2 @0.46), all first-quartile rows.
- bc630ef4/8abe30d4: the clever covariate's quotient as Σ W S(u−) dΛ / S (no cancellation); SURVIVAL_FLOOR refusal removed, narrower DataError below 1e-250. Implementation review 2 approved with fixes (impl-review-a.md); minors fixed in 47a19d04. Review finding 2: both merged studies' recorded failures are this refusal, so both regenerate in PR A (plan 5.2 already regenerates continuous-time-survival; continuous-survival-functionals added).
- Pilot rerun at 47a19d04 (brief a3): all cells from scratch, V1/V4 2,000, others 1,000. Then pilot-diagnosis.md for the departures, then the declaration.

## 2026-11-14 19:45Z: V3 gated, pilot diagnosed, design re-review 3

- Pilot rerun at 47a19d04 (aa2c4167): no fit lost. Adding V3 kept the count at 6,000, so Eric gated V3 (19:10Z, decision card). eff7744a/e9418d94: V2 the only reported cell; MEASURED_N falls to 500 if every V3 primary row passes; (a2) owns the heavy-weight cell only.
- V3 extension to 2,000 (f30799f2): 5 kept refusals (3 combined-jump DataError, 2 no treated cause-2 event by 0.46), predicted bound exceedance 0.00014.
- pilot-diagnosis.md (95566eb8, fixed in 2221f6b3): six first-quartile departures, none a defect; at 6,000 the five under-width rows will read red with intervals excluding 1, routed now: not gates, share floor stays 0.40, (a2). Design re-review 3: approve with fixes, all applied; plan 5.2 amended (both continuous-time studies regenerate on either path).
- Next: declared run at 2221f6b3 (about 40 CPU-h, 60 with margin, cloud).

## 2026-11-14 19:55Z: owed to X106 C1 (memory guard)

- After the declared run lands and before PR A merges: replace engine.py's sparse `floored = (indices, ratios)` with one dense float64 (2,n,M) array of min(1, product/floor) (16·n·M bytes, data-independent, bit-identical), and tell the C1 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9SaomNj6Tu4eeat8yb9BDjG). Result-neutral refactor: declare it in provenance-revisions.md if a manifest hashes engine.py.
- Regenerations under S: if C1 has merged, cap jobs (C1 predicts ~3.3 GB per fit for the 4k cells: 3 jobs cloud, 9 local) or use tests.parallel.memory_capped_workers.
- C1's exact numbers (20:35Z, rows/X106/C1/acceptance.md in plans): continuous-time-survival 1k cells ~0.2 GB per fit; 4k cells (both_fs_4k, both_cf_4k, positivity_4k) ~2.9 GB, ~3.1 GB with S's dense ratio array. If C1 has merged: at most 3 jobs on the cloud class, 8 locally; check jobs × (peak + 0.3 GB) ≤ available memory.
- 21:49Z: C1 memory guard merged on main (#687, 132849b6). After the declared run: merge main into x6-part-a, add the dense ratio array (16nM) and the bc630ef4 walk temporaries to src/cleverly/survival/_memory.py, rerun tests/unit/test_continuous_survival_memory.py (peak ≤ prediction, within 10%).
- 11-15 00:20Z: X106 C2 (bounded-memory continuous survival, plans branch claude/project-thread-6dfcms, rows/X106/C2/comparison-plan.md) lands on main without waiting; second to merge ports. walk() becomes a chunk-pass driver (move the `_direction(..., current)` change into it); predictable_covariance runs per unit block and drops the dense reach array; keep tests/unit/_continuous_dense_reference.py in step if PR A lands second. Restricted means differ from main in the last bits under C2, so a functionals regeneration on a commit with C2 doubles as C2's evidence.

## RESTART HERE (2026-11-15 00:50Z, paused for usage)

State: PR A code is final for the declared run at cleverly-tmle `claude/x6-part-a` @ 2221f6b3 (pushed, clean). The declared run of `continuous-survival-variance` is running on runner thread cmsg_01SGEzGjUnRawkmyRzYxJfL93AhZHDcX1uji7zHgiNCaMR (started 11-14 19:37Z, ~10,000 of ~30,000 primary fits at 23:45Z; ETA ~08:00 to 10:00Z 11-15). It commits the record to `claude/x6-part-a` and reports to the X6 thread.

Next steps, in order:
1. When the runner reports: read `ship-rule.csv`, `floors.csv` and the verdicts; run `pytest -q tests/unit/test_continuous_survival_variance_design.py`. If S fails the ship rule, revert the default to `"influence_curve"` (regenerate.py red-cell readings say exactly what moves). First-quartile reds are expected and routed (pilot-diagnosis.md).
2. Merge cleverly-tmle main into x6-part-a (C1 #687 memory guard, X101 PR 1 #671 _initial/_target split, release changes). Then: add the dense float64 (2,n,M) ratio array refactor (replace sparse `floored`; result-neutral, bit-identical) and the stable-conditional-risk walk temporaries to `src/cleverly/survival/_memory.py`; rerun `tests/unit/test_continuous_survival_memory.py`. Tell the C1 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9SaomNj6Tu4eeat8yb9BDjG). If X106 C2 has landed, port per the 00:20Z note above.
3. Regenerate both continuous-time studies on the merged commit (plan 5.2 amendment, needed on either path): `continuous-time-survival` (~100 CPU-h, local queue; if C1 is on main cap at 8 local jobs, 3 cloud) and `continuous-survival-functionals` (~16 CPU-h cloud). Write runner briefs from runner-brief-c.md / runner-brief-a.md.
4. Implementation review of the merge and refactor, register the study (interval-audit screen row, clause-bindings rows, validation grid), open PR A, merge on green.
5. After PR A: tell the X101 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9SP6yrjhmKBfjXvT3nKP8hF) to rerun its subset-rho cells if S ships; then PRs B, D, F; E after X70 (b2).
- 00:48Z: X106 C2 design accepted (plans #671, rows/X106/C2/comparison-plan.md section 7 = X6 porting); a continuation thread implements it on main without waiting for PR A.
- 01:15Z: declared run crashed at 00:58Z on an uncaught CapabilityError (no treated cause-2 event by 0.46); 0cb80a56 makes the two data-dependent refusals DataError (recorded lost replicates, as the pilot counted them; design re-review 3 already judged them legitimate and inside the bound). Checkpoints not reusable (resume key holds HEAD); relaunch from zero per runner-brief-a2.md.

## 2026-11-15 11:05Z: declared run PASSED (paused for usage; result recorded only)

- `continuous-survival-variance` at 0cb80a56, record 270feb4d on claude/x6-part-a (runner, 9h55m). Driver exit 0: every gated verdict passed. V3 lost 12 of 6,000 fits (DataError, combined Breslow jump), under the 0.01 bound.
- ship-rule.csv: S ships (harm 0, benefit 20); controls behave (s_pv115 4 harm rows, s_pv130 16, s_never and s_shrunk do not ship; instrument_ok everywhere). So the default stays "switched".
- floor_values: default s, r_prim 0.2458, share floor stays 0.40, r_cal None, MEASURED_N falls to 500 (every gated V3 row passed).
- Only failing design test: test_the_floor_constants_are_pending_until_the_run, which wants the measured constants written into src/cleverly/survival/result.py (MEASURED_REL_SD = 0.2458..., MEASURED_N = 500, and whatever else the test reads).

Next on restart: (1) write the measured constants and rerun the design test; (2) then steps 2 to 5 of RESTART HERE above (merge main, memory-guard terms and dense ratio refactor, both continuous-time regenerations, review, register, PR).

## 2026-11-18 01:10Z: resumed after the pause

- Done: measured constants (99b76e2e); main merged with C1 memory terms and the dense ratio (4736c5a3, pilot refits bit-identical); both regeneration briefs written (16b4f90).
- `continuous-survival-functionals` regeneration running on cloud runner thread cmsg_01SGEzGjUnRawkmyRzYxJfL93AhZHDcX1uji7zHgiNCaMR at 4736c5a3, pushing to `claude/x6-functionals-regen` (~34 CPU-h). Fix-17 does not change its fits.
- `continuous-time-survival` regeneration: started locally at 4736c5a3 00:50Z, then STOPPED (asked coordinator 01:08Z) because Fix-17 (#699, CoxHazard separated data, thread cmsg_01SGEzGjUnRawkmyRzYxJfL9C6UdVWHzsMso9iowD4hHLq) changes the positivity law behind its reported cell positivity_4k. Next: when #699 merges, merge main into x6-part-a, push, and send the coordinator runner-brief-cts-regen.md at the new SHA. Local queue order: Fix-3 regenerations first.
- Registration of `continuous-survival-variance` (evidence page, grid, interval-audit row, bindings, prose) resumed from the uncommitted draft a container restart left in x6-a.
- Then: merge the functionals record, implementation review of all of PR A, open PR A, merge on green. Notify X101, C1 (dense ratio done), C2 (porting) after.
- 01:45Z: registration committed and pushed (3cf2ce23 register; 4b071f81 publish results). No clause bindings needed (0 clauses). Off the validation grid (no property cell; GATED_OFF_GRID). For the implementation review: `property_verdicts.read_property_table()` fills missing verdict columns only for an EMPTY properties.csv (the committed record's header is `property,cell,passed`, manifest-hashed), and the study now writes the full header. Judge whether that is acceptable or whether the record's header should be fixed instead. After the regenerations: continuous-time-survival.md's "regenerate under the switched default" sentence, both studies' pages, and the interval-audit screen rows.
- 03:00Z: impl review 3 (da40ffa): approve with fixes. Fixed and pushed (951b0f9e size floor per fit: 500 without horizons citing the variance study, 1,000 FUNCTIONALS_N with horizons; 3b3354bf empty property tables keyed off record.property_cells, make_estimate switched branch refuses node/policy args, one VarianceSource). No study records support labels, so the in-flight functionals regen stays valid. Remaining merge condition B1: both regenerations committed. N3, N4 notes left; N5 with the regeneration.
- 02:50Z: X106 C2 code PR #702 open (thread cmsg_01SGEzGjUnRawkmyRzYxJfL94WSYf7X2yAEbckkxgNmDw7): chunked walk + per-phase _memory.py. C2 likely merges first, so PR A ports: map bc630ef4 conditional risk and the dense reach onto the blocks; check pilot refits bit-identical to PR A and the memory test within 10%. Told C2 what PR A adds. If C2 merges before the cts relaunch, relaunch on a commit with both Fix-17 and C2 ported.
- 02:50Z C2 port details (from C2 thread): conditional risk goes in `_chunked.Plan.direction` / `DensePlan` (per-row reverse cumsum inside a block; dropped grid times have dLambda 0). Must also (a) rederive the dropped-column overflow bound (`reach` in _chunked.py, `_FitPlan.overflow`; current form d = W_l - sum_j (R_j - F_j W_j)/S) for the new direction, checked by test_continuous_survival_blocks.py overflow and three-mutation tests; (b) move tests/unit/_continuous_dense_reference.py and _continuous_dense_golden.py to PR A's walk and numbers. Keep the floored ratio dense (16nM term in the per-phase model); C2 blocks the reach as a follow-up after PR A. C2 pings when #702 merges.
- 05:20Z: Fix-17 merged (#699, main cdfcc610). Main merged into x6-part-a at 01c425bd (roadmap conflict: took main's X91/X6 table lines); continuous-survival tests 5,148 passed; 2-replicate cts smoke at 01c425bd ends with the expected "independent performance gates failed". runner-brief-cts-regen.md now names 01c425bd; sent to the coordinator for the local queue.
- 05:35Z: functionals runner's machine restarted (12,305 of ~19,000 fits checkpointed). Guard refused HEAD 4736c5a3 vs upstream 01c425bd. Pushed origin/claude/x6-functionals-regen at 4736c5a3; runner resumes there with that upstream (Fix-17 changes no functionals fit) and pushes the record to it.
- 08:40Z: functionals regeneration PASSED (record 01c48998 on claude/x6-functionals-regen, run at 4736c5a3, 1 lost fit of 14,800; property-failure files gone since no property fit failed). Merged LOCALLY into x6-part-a as aa68aae6, NOT pushed: the cts local run is pinned to claude/x6-part-a = 01c425bd. Design/provenance tests pass; four functionals evidence-page tests fail until the page is republished (agent doing it, local commit). Push x6-part-a only after the cts run has committed its record (it rebases onto origin), or push earlier only if the cts run has not started (then update its brief).
- 09:15Z: functionals page republished (d2b949e5, local on x6-part-a; backed up as origin/claude/x6-functionals-regen = d2b949e5). Coverage 0.939-0.954, SE ratio 0.988-1.018, lost 1 of 14,800. Audit screen unchanged. When cts lands: rewrite the functionals page's "at or above the continuous-time-survival row (still IC)" comparison, N5 items, the cts page/grid/audit row. Then push x6-part-a (git pull --no-rebase origin claude/x6-part-a first to take the cts record), open PR A.
- 09:56Z coordinator: the moment PR A merges, message the refutation thread "Review refutation and sensitivity coverage" (cmsg_01SGEzGjUnRawkmyRzYxJfL9SP6yrjhmKBfjXvT3nKP8hF); X101 PR 2's pilot waits on it.
- 11:29Z: cts regeneration started locally at 01c425bd on 6 jobs, ~17 h (ETA ~11-19 04:30Z). Scratch C:\Users\erics\AppData\Local\cleverly\runs\continuous-time-survival\3c3768c76186. Keep claude/x6-part-a at 01c425bd until it commits (a relaunch needs HEAD = upstream).
- 15:30Z: C2 (#702, main 1a17f11) merged; PR A ported (cd9366c3 merge, 1ffa9025 dense reference/golden + overflow witnesses, 879de7cd docs), pushed only to origin/claude/x6-functionals-regen = 879de7cd; x6-part-a local matches. Risk fits bit-identical to d2b949e5 (variance, cts 1k/4k/positivity), so the cts record at 01c425bd stays valid. Functionals restricted means differ ~1e-13 relative from block-size BLAS order (bit-identical at block = n): rounding, not result-determining, so the 4736c5a3 record stands. Switched predictable pass stays dense ((32J+64)nM + 16JnM bytes); C2 blocks it after PR A merges. Review 4 of the port running.
- 16:00Z: Review 4 of the port (86d6fe5): port faithful; B4-1 blocking = dense switched predictable pass breaks C2's bounded memory (plan C2 §7). Decided: block it inside PR A now (C2 thread told, no follow-up needed from them). Agent fixing B4-1, S4-1 (J≥2,Q≥3 memory under-prediction), S4-2 (refusal text, study.py variance), N4-1 (mixed-sign witness); pushes to claude/x6-functionals-regen only. Review 4's "B2 stays open" is stale: B2 fixed in 951b0f9e.
- 17:00Z: Review 4 fixes at 08d4b507 (origin/claude/x6-functionals-regen; local x6-part-a): predictable variation accumulated per buffer in the final pass (engine._Predictable, _targeting.PredictableVariation), refusal text names phase + influence_curve size, study.py spelled call has variance, mixed-sign witness. Default fit n=100k: 0.63 GiB (was 536.5). Equivalence vs 879de7cd: all estimates/SEs bit-identical, same switch decisions on 1,605 targets; one functionals plug-in cov entry 1.5e-16. Open: _PV_BLOCK_CELLS=6e6 fixed overhead ~0.4 GB (lowering moves SEs in last bit; separate decision, not now). Review 5 running.
- 18:00Z: Review 5 (21820ad): fixes correct; S5-1/N5-1/N5-2 fixed in bdd7b0e2 (multi-buffer and floor-binding bitwise cases, both mutations caught). Code complete. origin/claude/x6-functionals-regen = bdd7b0e2 = local x6-part-a. Waiting only on the cts record (ETA ~11-19 04:30Z): then pull --no-rebase origin claude/x6-part-a into x6-part-a, publish cts results (page, grid, audit row, N5 text, functionals page's comparison sentence), push claude/x6-part-a, open PR A, subscribe, merge on green, notify X101 (SP6yrjhm...), C2, C1.
- 11-19 03:15Z: cts regeneration PASSED at 01c425bd (record 1633dc1a on claude/x6-part-a; 15h38m on 6 jobs; positivity_4k lost 36/7200, reported cell). Merged locally (4cac8f0f). Main is 134 ahead with conflicts (influence.py, _memory.py, engine.py; #713 threads walk blocks: _Predictable.add must run in the ordered commit step). Agent merging main + publishing cts results, then pushes claude/x6-part-a. Next: open PR A, subscribe, merge on green, notify X101/C2/C1.
- 11-19 ~04:30Z: main merged (4ea24c89, #713 threads: _Predictable.add in ordered commit step), cts results published (e7f65315, 180f47fd); head 180f47fd. PR A opened: cleverly-tmle #723, subscribed. Merge on green; then notify X101 refutation thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9SP6yrjhmKBfjXvT3nKP8hF), C2 thread, C1 thread; update TRACKER row 58. Follow-up question (not blocking): in-sample fits could become supported (cts in-sample 0.919-0.962, variance V4 0.937-0.951).
- 11-19 07:40Z: PR A MERGED (cleverly-tmle #723, main 8950d563) after CI fixes (summary-fixture exemption for PredictableCovariance; asymmetric-audit screen rows + scope refit for the variance study, declared; band rerun and verdict-family readers through read_property_table). Notified X101 refutation, C2, C1 threads. Next: PRs B, D, F; E after X70 (b2); (a2) corrected first-quartile interval. Open question for Eric: in-sample fits supported?

## 2026-11-19 07:45Z: PR B started

- Plans #727 merged (bookkeeping). Coordinator 07:37Z: no stop at the pilot; PR B design goes through the Opus-medium study design review, fix findings, then send the runner brief to the coordinator for the declared run.
- cleverly-tmle worktree /home/user/x6-b, branch x6-part-b from main 8950d563, pushes to origin/claude/x6-part-b. Implementer agent: library J=1/J=3, study continuous-survival-causes (plan 5.3), pilot, calibration.
- PR B implemented and pushed (origin/claude/x6-part-b: 9608930e library + exact-law tests, 0e2aa71f study + pilot, a0cc7829 docs). No engine change needed for J=1/J=3; support via _causes_reasons, MEASURED_CAUSES={2} until the record passes, CAUSES_N=1,000. Study continuous-survival-causes: cells l1_cf_1k, l3_cf_1k (n=1,000), gated median+UQ risks/RDs (6+18), calibration l1_rd/l3_rd at 3,200, DR controls on 1,000 draws; R=7,200; seeds 2026611561/2. Pilot clean (L1 cov 0.9465-0.959, L3 0.9345-0.959; every control power 1.0). Budget ~26 CPU-h (39 margin), cloud. Design review B running (rows/X6/design-review-b.md).
- 11-19: design review b (ccfb60a, 601d57a): declare after fixes. Fixed at 820bdc39 (SEED 2026611563, robustness 1,600, label texts, X6 tag, pilot failure check). Plan 5.3 amended (ad95a3a). Runner brief rows/X6/runner-brief-b.md sent to coordinator (~28 CPU-h cloud). Record pushes to claude/x6-part-b. Then: register the study, MEASURED_CAUSES from the record, impl review, PR B, merge.
- 10:05Z: PR B declared run started on runner thread cmsg_01SGEzGjUnRawkmyRzYxJfL9GJJoixDzZZXWESiwLpjh3J at 820bdc39. Impl review B running (rows/X6/impl-review-b.md); label/doc/test fixes wait until the record lands (don't move the pinned branch).
