# X106 part K2c-2 acceptance review: `CTMLE(l1_solver="glmstar")`

Reviewer: Opus acceptance-review subagent, 2026-11-19, independent of the implementer's context.
Reviewed: [acceptance packet](K2c-acceptance.md); [plan rev 3.1](K2c-plan.md), in particular
"Tolerances, margins and δ", "K2c-2", "Acceptance cells" and "Implementation amendments (K2c-2,
2026-11-19)"; [implementation review](K2c-implementation-review.md); the procedure
`external-review/scaling-assessment-2026-11-14/review-procedure.md` ("Acceptance packet and
reviewer verdict"). Evidence: `evidence/k2c-accept/` (every file) and `evidence/k2c-replay/`
(`replay.py`, `judge.py`, `drill.py`, `pilot/`, `run/`). Code: cleverly-tmle branch
`claude/project-thread-dowgzn`, HEAD `84053d0`, with `git diff 69d4eff HEAD -- src/` and
`git diff c457d68 HEAD`. I recomputed every timing cell with `stats.py` and recomputed the replay
statistics from `run/replay.jsonl.gz`, `run/near-ties.json` and `pilot/pilot.jsonl` with my own
scripts. I ran `tests/unit/test_l1_glmstar.py` on HEAD (`OMP_NUM_THREADS=1
CLEVERLY_REQUIRE_GLMSTAR=1`: 53 passed in 22 s). I ran no timing or replay job and changed no code
or evidence. This file is the only file written.

## Verdict: ACCEPT AFTER FIXES

| part | verdict | basis |
| --- | --- | --- |
| Timing (G1, G2, N1 time and memory, N3, descriptive) | **ACCEPT** | Every cell recomputes and clears its declared limit on the declared pairs. The first-run N1 memory outlier needs an honest timeline and attribution (finding 3), not a rerun of the acceptance cells |
| Replay, binary paths (14,107 keys) | **ACCEPT, explanation of the 917 REVISE keys accepted** | No decision or active-set flip. The 917 keys are all the "outside tolerance, no flip" kind. The amplification explanation holds against the data, with corrections to its numbers and two contributing factors it leaves out (finding 2). The largest change is 1.03e-6 of a standard error |
| Replay, three-class paths (21 keys; 5,400 margin keys) | **Not yet evidenced** (finding 1) | The harness never captured the C-TMLE record of any three-class fit, and the judge treats that as agreement. The selection and the derivative penalty pair were not compared on these keys, and their risk margins were never measured. Indirect evidence makes a flip unlikely, but the packet and the technical reference claim a comparison that did not happen |
| Result neutrality `69d4eff` to `84053d0` | **Holds** | Every change is inert on a path glmstar solves with `jerr <= 0`, which is every path in both evidence sets |
| Docs | **Accept after fixes** (findings 1, 4, 5) | The measured bounds are right. The "no ... differed" sentence covers keys that were never compared, and the `CTMLE` docstring still implies estimates agree to the KKT tolerance |
| Implementation amendments | **Acceptable** | Each departure is the conservative side or immaterial. One unlisted plan step (committed-row reproduction) holds when I check it (finding 6) |

Counts: 0 blocker, 1 major, 4 minor, 3 nit. Finding 1 needs a short runner job. If that job finds
no flip above δ and no REVISE of a new kind, I do not need to see the result again. Close the other
findings in the packet, plan and docs before the PR opens.

## Central question: the 917 REVISE keys

**The numbers hold.** From `run/replay.jsonl.gz` (28,256 lines, 14,128 pairs, all paired) I get
917 REVISE keys, all in `ctmle-derivative`: 706 standard error only, 50 estimate only, 161 both.
The largest changes are 2.718e-8 in an estimate (`double_robustness/missing_outcome_treatment_correct`,
replicate key position 25293, 0.101259020 against 0.101259047) and 2.896e-9 in a standard error
(`double_robustness/treatment_correct`, position 19409). The medians among the 917 are 4.16e-10 and
5.29e-11. The REVISE rate by the pair's smaller penalty reproduces exactly: 31% of 107, 41% of 290,
6.4% of 8,011, 4.8% of 4,721 and 2.5% of 883 (14,012 keys; the other 9 are the three-class keys of
finding 1, which carry no recorded pair). Outside `ctmle-derivative` the largest changes are
1.4e-11 and 2.5e-12. No key has a line-level error, a recorded decision flip or an active-set flip.

**The amplification claim is supported.** If a path change of order 1e-10 in `g` enters through
`(g − g+)/g`, the estimate change should scale like `prob_gap / |g − g+|`, and near the
unpenalized end `|g − g+|` is roughly proportional to the penalty gap `|λ − λ+|`. On the 9,314
single-pair keys, a log-log fit of the estimate change on `|λ − λ+|` has slope −1.20 (standard
error change: −1.11). With the path change added as a second regressor, its elasticity is 0.80 and
the penalty-gap slope stays at −1.21. The median estimate change falls by a factor of 13 from the
smallest to the largest decile of `|λ − λ+|` (3.5e-11 to 2.7e-12), and the 95th percentile by a
factor of 19. That is the dose-response the packet describes.

**Two contributing factors the packet does not name.** Neither is a defect, but both belong in the
explanation:
- *Outcome misspecification.* Within one penalty band (smaller penalty 1e-4 to 5e-4), the REVISE
  rate is 19.8% in `double_robustness/treatment_correct`, 12.4% in
  `missing_outcome_treatment_correct` and 10.6% in `cross_fitted_treatment_correct`, against 1.3%
  in `outcome_correct` and 1.1% in `both_wrong`. When the initial outcome regression is wrong, the
  fluctuation moves further along the derivative column, so a perturbation of that column moves
  the estimate more. This is the same mechanism with a second multiplier, and it is why the
  pilot, which held no treatment-correct derivative cell, saw so little.
- *Polish.* Within each penalty band and pair count (1 or 5), keys with at least one polished path
  have two to five times the REVISE rate of keys with none (for example 25.0% against 4.6% at
  5e-4 to 1e-3 with five pairs). Polished paths have a median path change of 3.0e-10 against
  2.3e-10. A polished start ends at the same `1e-10` KKT bound as an unpolished one, so this stays
  inside the contract, but the packet's "the paths are not worse on these keys" is true only in
  aggregate.

**Nothing else is going on.** The REVISE keys are spread over 18 of the 20 derivative cells, with no
cell holding more than 16% of them (`clustered_inference/cluster_robust` 142). Missing outcomes
raise the rate modestly (7.9% against 3.2% for `interval_calibration/missing_outcome` against
`in_sample`, within the same band), consistent with the larger inverse weights. The cluster-robust
standard error exceeds tolerance more often than the ordinary one on the same keys (134 against 64
row-level exceedances), which is the larger standard error (about 0.033 against 0.022) scaling the
same relative change. Relative standard-error changes are at most 1.0e-7 on every key, so the SE
formula is not a separate source. `ate__targeted`'s untargeted row has an identical estimate in both
arms, as it should, since it does not read `g`.

**The pilot did under-sample the tail.** The pilot's 10 derivative keys
(`pilot/pilot.jsonl`) had smallest penalties from 3.7e-4 to 9.4e-3, three of them at n = 500, and
none in a treatment-correct cell or a three-class cell. The replay set is not a random sample
either: 13,984 of the 14,021 derivative keys are risk near ties, which concentrate at small
penalties (median smaller penalty 4.5e-4 against 3.3e-3 for the other 37). So the 6.5% rate is a
rate on an enriched set, not a population rate.

**Judgment.** The explanation suffices for the binary keys. Every discrete decision that was compared
agrees, the changes are at most 1.03e-6 of a standard error, and their size follows the mechanism
the packet names. Keeping the pre-declared tolerances and reporting the REVISE count, instead of
re-deriving a looser tolerance after the fact, is the right call. Two things are still needed: the
three-class keys must actually be compared (finding 1), and the explanation's text needs the
corrections in finding 2, including a plan-amendment row that records the exceedance and its
disposition.

## Findings

### Major

**1. The replay never captured a three-class C-TMLE record, and the judge reads that as agreement.**
`evidence/k2c-replay/replay.py:194-203` and `:220-223`; `judge.py:46-51`, `:131-136`, `:203-208`.

*Problem.* `_record` calls `getattr(single, "estimate", None)`. On a multi-arm result, that property
raises `ValueError` ("this result contains multiple parameters"), not `AttributeError`, so
`getattr`'s default does not apply. `recorded_fit` catches the exception and stores
`{"error": <traceback>}` in place of the record. That happened on every three-class key: 12
`multi_arm/lasso_treatment_correct` keys and 9 derivative multi-arm keys in the replay, and 5,400
margin-pass keys (1,200 lasso, 4,200 derivative). The judge never looks for that field. `_decisions`
returns `None` for a record without `type` on both arms, so the selection, final step, patience stop,
constructed path and derivative penalty pair compare equal without being read. `_risk_margin`
returns infinity, so no three-class key could become a risk near tie. The line-level `error` is
`None`, so "no key had an error" is literally true and misleading. Four of the 9 derivative
three-class keys are among the 917 REVISE keys (largest estimate change 9.0e-9), and the packet's
penalty-band explanation cannot cover them because their pair was not recorded. The packet's
path-change figures (4.3e-10 REVISE, 5.7e-10 agreeing) also silently exclude these keys; with them
the maxima are 6.2e-10 and 7.6e-10.

The plan names the three-class path explicitly: "the lasso cells, including the `multi_arm` pair
(three-class path)". That path polishes most (297 polished penalties on the 12 lasso keys; 107 to 254
per derivative key), which is why N3 exists.

*What makes a flip unlikely.* Active-set flips were read from the paths and are 0 on all 21 keys. The
12 lasso three-class keys have estimates within 2.4e-12 and standard errors within 2.4e-13, far
smaller than any change of selected candidate would give. All 14 N3 timing runs at 100k have the
same `selected`, `final` and `stopped_at` in both arms (`results.jsonl`). That is evidence, but it
is not the comparison the packet and the technical reference describe.

*Fix.*
1. In `replay.py`, catch `ValueError` as well as `AttributeError` when reading `single.estimate`, or
   record `psi` per parameter, so the record is always captured.
2. In `judge.py`, class a pair as REVISE ("record not captured") when either arm's record carries
   `error` or lacks `type`, and add that case to `selftest.py`'s controls.
3. Have the runner rerun the margin pass on the 5,400 three-class keys (built-in arm only; at about
   8 s per derivative key that is roughly 2.5 h on 4 cores), recompute their near ties, and replay
   those near ties plus the 21 existing three-class keys in both arms. Judge against the unchanged
   `pilot/tolerances.json`.
4. Report the result in the packet's replay table and in the technical reference. If there is no
   flip above δ and every REVISE is of the existing kind, add it to the explanation and I do not
   need to see it again. Any flip above δ returns K2c-2 to REVISE.

### Minor

**2. The explanation of the 917 keys needs corrected numbers, its missing factors and a plan record.**
`K2c-acceptance.md`, "The 917 REVISE keys" and "Reading"; `K2c-plan.md`, amendments table.

*Problem.*
- "Relative change at most about 3e-7 in an estimate" is the top key's ratio only. The largest
  relative change over all derivative keys is 2.4e-6 (an estimate near zero under the sharp null).
  Relative change is the wrong scale near zero. In standard-error units the maximum is 1.03e-6 for
  the estimate and 1.0e-7 for the standard error, which is the figure that supports "rounding-scale".
- The path-change comparison omits the three-class keys (finding 1) and hides the polish effect
  (see "Two contributing factors" above).
- The explanation omits outcome misspecification, which multiplies the effect by about ten within a
  penalty band and explains why the pilot saw almost nothing.
- Plan step 7 calls these keys "a defect to explain before merge". The amendments table does not
  record that the declared tolerances were exceeded on 917 keys and accepted as explained.

*Fix.* Replace the relative-change sentence with the standard-error-unit bounds. State the path
figures by population (binary and three-class). Add the misspecification and polish factors in one
sentence each, with the band rates above. Add an amendment row: "917 derivative keys exceeded the
estimate or SE tolerance with no flip; accepted as explained by the acceptance review; tolerances
unchanged." Optional, not a merge condition: a deliberate control that perturbs the built-in path
itself by about 2.5e-10 (for example the built-in solver at KKT tolerance 1e-12 against 1e-10) on
the eight drilled keys. If it moves those estimates by similar amounts, the "property of the
derivative estimator, not of glmstar" reading becomes a measurement rather than an inference.

**3. The clean rerun of G1 and N1 was declared after the first run had finished, and contention does
not explain the memory spike.** `K2c-acceptance.md`, "First G1 and N1 run";
`evidence/k2c-accept/accept2.sh`, `results.jsonl`, `drive.py:49-57`.

*Problem.* Using the system-monotonic `parent_t` anchored to `accept2.log`'s modification time, the
first run's last N1 pair finished at about 08:54:50, and `accept2.sh` was written at 08:55:40. The
rerun was declared before it ran, as the packet says, but after the first run's G1 and N1 results
existed, and the rerun changed the N1 memory verdict. The first run fails (glmstar / built-in 1.100,
upper bound 1.297). The pooled 14 pairs are 1.063, upper 1.144. The clean rerun is 1.028, upper
1.029. The packet attributes the spike to "a sampling or allocator transient in a contended run".
CPU contention changes wall time but cannot raise a process's own resident memory. The spike was in
the glmstar arm (pair 1: peak 735 MiB against about 560 MiB; incremental 463 against 288 MiB).
`drive.py` sums RSS over the child's whole process tree, so a short-lived grandchild process would
count. The glmstar arm also shows variable retained memory in the clean rerun: end-of-stage RSS is
483 MiB in pairs 0 and 4 against 367 MiB in the others, while the built-in arm is 317 MiB in every
pair. The wall cells are unaffected: the first run's G1 (1.311, lower 1.296) and N1 (1.353) both
pass on their own.

*Fix.* In the packet, give the timeline as it was and drop the contention attribution. Report the
pooled 14-pair memory figure beside the acceptance figure. Then either run a short diagnostic (about
20 single-arm N1 runs per arm on an idle machine, recording the parent's and any child's RSS
separately) and state what it shows, or state plainly that the glmstar arm showed one transient of
about +185 MiB in 19 N1 runs (pilot, accept, accept2), cause unknown. If the diagnostic reproduces
the transient, add it to the option's declared fixed cost in the technical reference. The
acceptance cell itself does not need rerunning.

**4. The `CTMLE` docstring still says the estimate agrees to the KKT tolerance.**
`src/cleverly/estimators/ctmle.py:2036-2039` (and, more loosely, `src/cleverly/methods.py:1594-1597`).

*Problem.* "The paths therefore agree with `"builtin"` to that tolerance, not bitwise, and so do the
selection and the estimate" reads as the estimate agreeing to `1e-10`. Estimates differ by up to
2.7e-8, 270 times that. This is the overclaim implementation review finding 4 asked to remove. The
technical reference and the user guide ("to many digits") are now right.

*Fix.* Reword to: the paths agree to that tolerance; the selection agrees, and the estimate agrees
to many digits (in the replay, within 3e-8, about 1e-6 of a standard error), except at a near tie.
Make `methods.py` say the same.

**5. The packet names the wrong final head, and the docs build ran before the last docs commit.**
`K2c-acceptance.md`, procedure block, "Final head", "Handoff checks".

*Problem.* The branch head is `84053d0`, a docs-only commit on top of `c457d68` that adds the
replay sentences to `docs/technical-reference/collaborative-tmle.md`. The packet calls `c457d68` the
final head and reports `sphinx-build -W` on `c457d68` only. The prose check was rerun after the
sentence; the build was not. One new line in that paragraph is also longer than the surrounding
wrap ("a choice along the search is a near tie: a CV argmin, a step of the path construction, the
final step, the").

*Fix.* Update the procedure block and "Final head" to `84053d0` (adding that it changes only that
docs file). Rerun `nox -s docs` on the head that carries finding 1's and finding 4's text. Rewrap
the paragraph.

### Nit

**6. Plan step 2's committed-row reproduction is not mentioned, but it holds.** `K2c-plan.md`
tolerances step 2: "The pass also reproduces the committed rows of the keys it refits". Neither the
amendments table nor the packet mentions it. I matched the replay's built-in arm against
`tests/canonical/ctmle_derivative/property-replicates.parquet` on all 13,597 derivative property
keys. The largest estimate difference is 5.3e-10 (459 keys above 1e-12; median 6e-16), from library
drift since the study was generated. That noise floor is about half the declared estimate tolerance
of 1.12e-9, which is worth one sentence because it shows how tight that tolerance is. It is not
correlated with the glmstar changes (log-log correlation 0.10), so it measures a different source.
Fix: add the check and its figure to the packet's replay section.

**7. The `absent_class` reorder is not "same outcome" without glmstar installed.**
`src/cleverly/learners/_glmstar.py:150-154`. With glmstar missing, a path with an absent class now
falls back with a warning instead of raising the install `ImportError`. The next path without an
absent class still raises it, and neither evidence set can reach this case. Fix: say "same outcome
when glmstar is installed" in the packet's "Final head".

**8. "14,128 replayed fits" counts keys, not fits.** `docs/technical-reference/collaborative-tmle.md`
replay sentence. A key is one study replicate, and 4,698 derivative keys carry five cross-fitted
pairs. Fix: "14,128 replayed study replicates".

## Checked and correct

- **Every timing cell recomputes** with `stats.py` from `results.jsonl` (118 runs, all
  `completed`, `isolation_ok` true in all 118; built-in head `2e52eb6`, glmstar head `69d4eff` in
  every run):

  | cell | label, seed | pairs | ratio (built-in / glmstar) | 95% bounds | sd log | rule | outcome |
  | --- | --- | ---: | ---: | --- | ---: | --- | --- |
  | G1 pilot | pilot 501 | 5 | 1.335 | 1.310 to 1.360 | 0.015 | asks 7 | |
  | N1 pilot | pilot 503 | 5 | 1.366 | 1.259 to 1.483 | 0.066 | asks 7 | |
  | N3 pilot | pilot 505 | 5 | 2.270 | 2.223 to 2.319 | 0.017 | asks 7 | |
  | G1 first run (not used) | accept 511 | 7 | 1.311 | 1.296 to 1.327 | 0.012 | | would pass |
  | N1 first run (not used) | accept 513 | 7 | 1.353 | 1.316 to 1.392 | 0.030 | | would pass |
  | N1 memory, first run (not used) | accept 513 | 7 | 0.909 | 0.771 to 1.072 | 0.178 | | would fail (finding 3) |
  | **G1** | accept2 531 | 7 | 1.322 | 1.297 to 1.346 | 0.020 | lower ≥ 1.20 | PASS |
  | **N1 wall** | accept2 533 | 7 | 1.345 | 1.300 to 1.390 | 0.036 | glmstar / built-in upper 0.769 ≤ 1.10 | PASS |
  | **N1 memory** | accept2 533 | 7 | 0.973 | 0.972 to 0.974 | 0.001 | glmstar / built-in upper 1.029 ≤ 1.05 | PASS |
  | **N3** | accept 515 | 7 | 2.247 | 2.211 to 2.284 | 0.018 | glmstar / built-in upper 0.452 ≤ 1.10 | PASS |
  | **G2** | g2.log 517 | 10 | 4.408 | 4.310 to 4.509 | 0.032 | lower ≥ 2.0 | PASS |
  | D1 derivative_cv 100k | desc 521 | 3 | 2.796 | 2.730 to 2.863 | 0.010 | descriptive | |
  | D2 weighted 100k | desc 523 | 3 | 1.327 | 1.282 to 1.374 | 0.014 | descriptive | |
  | D3 p = 50, 10k | desc 525 | 3 | 2.133 | 2.062 to 2.206 | 0.014 | descriptive | |

  The medians and the fixed-cost figures in the packet match (`import_l1` about 0.41 to 0.58 s and
  about 42 MiB; whole-process peak about 50 MiB higher under glmstar).
- **Pair counts and orders.** Each pilot asked for 7 pairs (`stats.py`'s search starts at 7), and
  each acceptance cell used 7. The pilot thresholds for N1 and N3 were passed as 1.10 on the
  built-in / glmstar scale, which is stricter than the 1/1.10 nonregression limit and so asks for at
  least as many pairs. Every cell's recorded arm order equals the one its seed generates (11 cells).
- **Thresholds fixed before runs.** The stage-1 gate (projection 1.324 against 1.32) kept G1 at 1.20.
  `pilot.sh` is dated 07:06, `accept.sh` 08:27 after the pilot ended at 08:26, and no limit or seed
  changed. G2's 10 pairs, seed and limit are in `accept.sh` before it ran.
- **Selections agree in every timing pair.** All 59 pairs have the same `selected`, `final` and
  `stopped_at` in both arms, and every glmstar run records 0 polished and 0 fallbacks on the timed
  lasso cells. G2 records 0 polished and 0 fallbacks in all 10 pairs.
- **Replay outputs and tolerances.** `pilot/tolerances.json` was committed at 08:40 (`519640e5`),
  eleven hours before the replay outputs (`edbc1d87`). Its values are ten times the larger of the
  fixture and pilot measurements, as the rule says, from 30 pilot keys, all agreeing. No pilot key is
  in the replay set. The replay verdict's tally (13,211 agree, 917 REVISE) recomputes.
- **Near-tie accounting.** `run/near-ties.json` holds 13,984 keys over 38,570 margin keys, all in
  `ctmle-derivative`, as the packet says.
- **Result neutrality `69d4eff` to `84053d0`.** `git diff 69d4eff HEAD -- src/` touches the refusal
  text of `PER_ARM_PARAMETRIC_OPTIONS`, docstrings, `functools.cache` on `load()`, the
  pre-release floor, the `LogNet` identity check, the `absent_class` check before `load()`, the
  `jerr` reads with the `fatal` reason, the interface-error message, and `not residual <=
  KKT_TOLERANCE`. On a path where glmstar returns `jerr <= 0` and finite output, each of these runs
  the same arithmetic as before. glmnet's positive `jerr` codes are the fatal ones that leave no
  path, which `69d4eff` caught as `short_path` or raised. Neither evidence set reported a fallback.
  `git diff c457d68 HEAD` touches only `docs/technical-reference/collaborative-tmle.md`.
- **Witnesses.** `tests/unit/test_l1_glmstar.py` passes on HEAD (53 tests) and covers the keyword,
  loader, injected-outcome, adapter, edge-case and boundary-control classes the packet lists. The
  CI `glmstar` job's four rows and selections match the packet (`.github/workflows/ci.yml:252-278`);
  `TestTheSolver` in `tests/unit/test_ctmle_sequence_witness.py:153` is the solver-parametrized row.
- **Docs claims, other than findings 1, 4, 5 and 8.** The technical reference's measured bounds (3e-8
  and 3e-9, largest in the derivative strategy at small penalties) match the replay. The six
  fallback reasons match the code. The user guide's "matches the default to many digits ... except
  at a near tie" is accurate.
- **Implementation amendments.** `ImportError` for a missing or impostor package, `thresh=1e-18`
  (timed as shipped), `pmax=p+1`, the `fatal` and `absent_class` reasons, and the single
  `tolerances.json` are acceptable departures, as the implementation review judged. Classing
  unmeasured flips (final step, patience stop, path) as REVISE is the conservative side and is
  correctly implemented in `judge.py:_measured_flip`. The replay found no such flip, so the
  margin-pass blind spot cost nothing here. Dropping the five-key bitwise check is acceptable,
  because the wrapper returns the built-in call's output unchanged, and the committed-row check in
  finding 6 confirms the built-in arm reproduces the study to library-drift precision. The
  `ctmle_derivative_dr_pilot` exclusion is a design pilot, not a grid row.
- **Rollback.** The option is opt-in and the default path has no changed code, so reverting the
  merge commit is a complete rollback.
