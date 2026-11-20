# X106 part K2c acceptance packet (K2c-2, the optional glmstar L1 solver)

Plan: [K2c-plan.md](K2c-plan.md) rev 3.1 with its "Implementation amendments (K2c-2, 2026-11-19)"
table. Reviews: [design review 1](K2c-design-review.md), [2](K2c-design-review-2.md) and
[3](K2c-design-review-3.md) (K2c-2 REVISE on text only, fixed in rev 3.1);
[implementation review](K2c-implementation-review.md) (MERGE AFTER FIXES, 15 findings, remediation
below); acceptance review: [K2c-acceptance-review.md](K2c-acceptance-review.md). K2c-1 (bitwise built-in speedups) was withdrawn under its own
gate and is not part of this packet. Evidence: `evidence/k2c-stage0/`, `evidence/k2c-stage1/`
(prototype gate, corrected `RESULTS.md`), `evidence/k2c-accept/` (timing: `results.jsonl`,
`pilot.log`, `accept.log`, `accept2.log`, `g2.log`, `environment.json`, harness `child.py`,
`drive.py`, `stats.py`, `g2.py`, scripts `pilot.sh`, `accept.sh`, `accept2.sh`) and
`evidence/k2c-replay/` (decision equivalence: `replay.py`, `judge.py`, `selftest.py`,
`fixtures.py`, `fixtures.json`, `pilot/`, and the runner's `run/`).

## Procedure block

```text
Component / public entry point / owner: C-TMLE's own lasso candidate generator, the L1 path behind
  CTMLE(strategy="lasso") and CTMLE(strategy="derivative") without treatment_candidates=, and
  CollaborativeTMLEMethod; opt-in keyword l1_solver="glmstar", extra cleverly[glmstar] (not in
  `all`). Owner the cloud thread "Speed up C-TMLE candidate search".
Baseline revision / candidate revision / evidence directory: main 2e52eb6 (built-in solver) /
  cleverly-tmle branch claude/project-thread-dowgzn, timed and replayed at 69d4eff, final head
  eaf34f5 /
  rows/X106/K2/evidence/k2c-accept/ and k2c-replay/.
Claim: optimization acceptance of an opt-in accelerator; the default path is unchanged.
Mode: E (opt-in, not bitwise), under M1 (b) decision equivalence with declared tolerances.
Scope: lasso default grid at 10k and 100k, three-arm lasso at 100k, the whole path call at p = 20,
  descriptive derivative with cv_penalty, weighted lasso, p = 50. GLM(binomial) outcome,
  LogisticRegression treatment, data seed 20261114. Replay over every validation-grid study whose
  C-TMLE fits read the L1 path. Exclusions: L1Logistic (user nuisance learner, unaffected),
  SurvivalCTMLE (refuses l1_solver="glmstar"), ctmle_derivative_dr_pilot (design pilot).
Plan/design review: Opus medium subagents, three rounds; implementation review MERGE AFTER FIXES,
  remediated (table below).
Measurement: stage fit = CTMLE.fit after the import; glmstar import timed separately as import_l1;
  fresh subprocess per arm, PYTHONPATH=<worktree>/src, imported-path and sentinel isolation;
  threads 1; paired, arm order from the stated seed; plan 2.2 pair rule from a 5-pair pilot; 95% t
  bounds on the paired log ratio. G2 in one process, alternating, glmstar import paid first.
Acceptance limits: G1 lower bound at least 1.20; G2 lower bound at least 2.0; N1 wall upper bound
  of glmstar / built-in at most 1.10; N1 incremental fit-stage RSS at most 1.05 (20 MiB floor);
  N3 upper bound at most 1.10; replay with no REVISE outcome left unexplained.
Results: below. G1 1.32, G2 4.41, N1 and N3 faster under glmstar; replay 14,128 keys with no
  decision flip (with the three-class rerun, 14,861 keys), 1,451 derivative keys REVISE on
  estimate or SE changes of at most 7.6e-8 (2.6e-6 SE units) and 5.4e-9, explained below.
Semantics: decision equivalence by replay (selected candidate, final step, patience stop, path,
  derivative penalties, active sets exact except near ties inside delta; estimates and standard
  errors against the declared tolerances, exceedances reported and explained). Default path bitwise unchanged (no code on it changed).
Library/native decision: glmstar 0.7.1+ (GPL-2.0-only, Eric's choice 2026-11-18), optional extra,
  wheels for Linux x86-64, Windows amd64 and macOS arm64, CPython 3.11 to 3.14. Every declared
  glmstar failure falls back to the built-in path with a warning and a record field.
Verdict per component: K2c-2 READY. The acceptance review (ACCEPT AFTER FIXES) accepted the
  explanation of the first 917 REVISE keys and set the three-class rerun as the condition, needing
  no re-review if it found no flip above delta; it found none.
Rollback / follow-up owner, trigger and next checkpoint: revert the K2c-2 merge commit (the option
  is opt-in, so nothing else depends on it). Owner of the post-merge G1 rerun: the implementing
  thread; trigger: the merge; checkpoint: "After merge" below, before the progress line. Follow-up:
  K2d, a full algorithmic rewrite of the built-in solver (Eric 2026-11-19), its own plan.
```

## Stage-1 gate (before any pilot)

From `evidence/k2c-stage1/RESULTS.md`: path ratio r 3.155 at p = 4 and 3.498 at p = 20; projected
fit ratio 1.324 at p = 4, which clears 1.20 x 1.10 = 1.32, so G1 stayed at 1.20. Those numbers
were measured at the plan's `thresh=1e-14`; the shipped `1e-18` is faster (fewer polishes), and the
acceptance runs below use it.

## Timing: verdict READY

Built-in arm main `2e52eb6`, glmstar arm `69d4eff` (the final head differs only on paths
glmstar fails, see "Final head"). Ratios are built-in over glmstar; above 1 means glmstar is faster.

| cell | rule | label, seed | pairs | ratio | 95% bounds | outcome |
| --- | --- | --- | ---: | ---: | --- | --- |
| G1 lasso default grid, 100k | lower bound at least 1.20 | accept2 531 | 7 (pilot asked 7) | 1.322 | 1.297 to 1.346 | PASS |
| N1 lasso 10k, wall | glmstar / built-in upper bound at most 1.10 | accept2 533 | 7 (pilot asked 7) | 1.345 (glmstar faster) | glmstar / built-in at most 1 / 1.300 = 0.769 | PASS |
| N1 lasso 10k, incremental fit-stage RSS | glmstar / built-in at most 1.05 (20 MiB floor) | accept2 533 | 7 | glmstar / built-in 1.028 | upper 1.029 (+7.7 MiB, under the floor) | PASS |
| N3 three-arm lasso, 100k | glmstar / built-in upper bound at most 1.10 | accept 515 | 7 (pilot asked 7) | 2.247 (glmstar faster) | glmstar / built-in at most 1 / 2.211 = 0.452 | PASS |
| G2 whole path call, p = 20, n = 66,667 | lower bound at least 2.0 | g2.log 517 | 10 | 4.408 | 4.310 to 4.509 | PASS |
| D1 derivative with cv_penalty, 100k | descriptive | desc 521 | 3 | 2.796 | 2.730 to 2.863 | |
| D2 weighted lasso, 100k | descriptive | desc 523 | 3 | 1.327 | 1.282 to 1.374 | |
| D3 lasso p = 50, 10k | descriptive | desc 525 | 3 | 2.133 | 2.062 to 2.206 | |

Medians (fit stage): G1 116.4 s to 88.6 s; N1 12.15 s to 9.11 s; N3 495 s to 220 s; G2 path call
7.81 s to 1.78 s with 0 polished and 0 fallbacks in every pair; D1 35.0 s to 12.5 s; D2 115 s to
88 s; D3 32.0 s to 15.0 s. Every pair completed in both arms with isolation true.

**The option's fixed cost.** Importing glmstar (`import_l1`) takes about 0.44 s and about 43 MiB
resident (it imports pandas, statsmodels and matplotlib), once per process. Whole-process peak RSS
is about 50 MiB higher under glmstar in every cell (N1 510 to 560 MiB; G1 3,042 to 3,092 MiB);
the incremental fit-stage memory is within 10 MiB.

**First G1 and N1 run (reported, not used).** `accept.sh` ran G1 (seed 511) and N1 (seed 513)
while I ran niced pytest jobs on the same 4-core container. The first run's last N1 pair finished
at about 08:54:50 and I wrote `accept2.sh` (seeds 531 and 533) at 08:55:40, so the clean rerun was
declared before it ran but after the first G1 and N1 results existed (acceptance review finding 3).
Its pairs are the acceptance pairs. The first run's wall cells pass on their own: G1 1.311 (1.296
to 1.327), N1 1.353 (glmstar faster). Its N1 memory cell fails: glmstar / built-in 1.100, upper
bound 1.297, from one pair whose glmstar arm peaked about 185 MiB above the others (incremental 463
against 288 MiB). Pooled over all 14 N1 pairs the memory ratio is 1.063, upper bound 1.144; the
clean rerun alone is 1.028, upper 1.029. CPU contention cannot raise a process's own resident
memory, and `drive.py` sums RSS over the child's process tree, so the cause is unknown: the glmstar
arm showed one transient of about +185 MiB in 19 N1 runs (pilot, accept, accept2), and in the clean
rerun its end-of-stage RSS was 483 MiB in two pairs against 367 MiB in the other five, while the
built-in arm was 317 MiB in every pair. I report it as an unexplained memory variability of the
glmstar arm, not as a property ruled out. N3, G2 and the descriptive cells ran with the container
otherwise idle.

Pilot (5 pairs each, not counted): G1 1.335 (1.310 to 1.360), N1 1.366, N3 2.27; each asked for 7.

## Decision equivalence (replay): no decision flip; 1,451 REVISE on rounding-scale changes, explained

Runner thread "Run X106 K2c-2 glmstar replay", brief `evidence/k2c-replay/RUNNER.md`, on 69d4eff
with glmstar 0.7.1, 4 cores, threads 1 (`run/replay-environment.json`). Outputs on plans branch
`claude/x106-k2c-replay-run` (`f9ab175`), `rows/X106/K2/evidence/k2c-replay/run/`:
`margins.jsonl.gz`, `margins-environment.json`, `near-ties.json`, `replay.jsonl.gz`,
`replay-environment.json`, `replay-verdict.json`. Selftest: "judge controls: ok, 7 cases" and
"fallback: ok, 17 paths fell back without recursion".

Tolerances (`pilot/tolerances.json`, committed before the replay, from the fixtures and 30 pilot
keys, all agreeing): delta_active 1.02e-9 (gradient units), delta_risk 4.50e-8 (risk units),
estimate 1.12e-9, standard error 2.98e-11.

**Margin pass.** 38,570 path keys, 0 errors, 22,770 s wall. Near ties 13,984, all in
`ctmle-derivative`: 13,982 by the derivative CV-risk gap (best against second-best penalty, at most
delta_risk; adjacent small penalties score almost alike) and 3 by an active-set margin. Margin keys
per study: canonical-ctmle-sequences 6,390, option-patience 1,590, ctmle-derivative 30,590.

**Replay.** 14,128 keys (near ties, 50 random keys per study, the first key of every path-reading
cell), about 6 h wall on 4 cores, resumed once from `replay.jsonl`.

| study | keys | agree | near_tie | REVISE |
| --- | ---: | ---: | ---: | ---: |
| canonical-ctmle-sequences | 56 | 56 | 0 | 0 |
| option-patience | 51 | 51 | 0 | 0 |
| ctmle-derivative | 14,021 | 13,104 | 0 | 917 |

No key had an error, a decision flip (selected candidate, final step, patience stop, constructed
path, derivative penalty pair) or an active-set flip. Every probability change along the paths was
at most 7.6e-10. Outside `ctmle-derivative` the largest changes were 1.4e-11 (estimate) and 2.5e-12
(standard error).

**The first run's 917 REVISE keys (913 binary, 4 three-class).** Every one is the "estimate or standard error outside tolerance with no
flip" kind: 706 standard error only, 50 estimate only, 161 both. The largest changes are 2.72e-8 in
an estimate (0.101259020 against 0.101259047) and 2.90e-9 in a standard error; medians among the
917 are 4.2e-10 and 5.3e-11. I reproduced the top eight locally on 69d4eff bit for bit
(`evidence/k2c-replay/drill.py` reads the verdict, refits a key under both arms and prints the
changes).

Explanation:
- The paths are not worse on these keys. The median and maximum path probability change are
  2.5e-10 and 4.3e-10 on the REVISE keys against 2.3e-10 and 5.7e-10 on the agreeing ones.
- The derivative strategy amplifies the path change. Its clever covariate carries
  `h_a (g_a - g+_a) / g_a`, the difference between the mechanism and its partner at adjacent
  penalties. The amplification grows as the penalties shrink, where the two nearly coincide. The
  REVISE rate by the pair's smaller penalty: below 5e-5, 31% of 107 keys; 5e-5 to 1e-4, 41% of 290;
  1e-4 to 5e-4, 6.4% of 8,011; 5e-4 to 1e-3, 4.8% of 4,721; above 1e-3, 2.5% of 883. The lasso
  and patience keys of the other two studies, which carry no such difference, changed by less than
  1.5e-11.
- The tolerance under-sampled that tail. The pilot held 10 derivative keys, and their largest
  changes (1.1e-10 and 3.0e-12) set the tolerances at ten times those. Across 14,021 replayed keys,
  6.5% exceed them.

Two contributing factors, measured by the acceptance review within one penalty band: outcome
misspecification (the treatment-correct cells have 10 to 20% REVISE against about 1% in the
outcome-correct and both-wrong cells, and the pilot held none of them), and the polish (keys with a
polished path have 2 to 5 times the REVISE rate). The REVISE keys spread over 18 cells.

**Three-class keys (acceptance review finding 1).** The harness's `_record` raised on multi-arm
results (`single.estimate` raises `ValueError` there), so the C-TMLE records of every three-class
key were stored as errors, and the judge compared nothing on them: 5,400 margin keys and 21 replay
keys. I fixed `_record`, made the judge class a missing record as REVISE and the margin pass send it
to the replay as unmeasured, and added a selftest control for each ("judge controls: ok, 8 cases",
"multi-arm record: ok"). Then I reran on this container (4 cores, threads 1, head 69d4eff, glmstar
0.7.1, outputs in `evidence/k2c-replay/run-three-class/`):

- margin pass on the 5,400 three-class keys: 0 errors, 0 unmeasured, 737 near ties (all by the
  derivative CV-risk gap);
- replay of those 737 plus the 21 earlier keys, 754 keys: 216 agree, 538 REVISE, 0 near_tie;
- 0 decision flips and 0 active-set flips; every REVISE key is the estimate or standard-error kind
  (308 both, 192 standard error only, 38 estimate only), all in the derivative study's two
  multi-arm cells; the 12 lasso three-class keys agree;
- largest changes 7.6e-8 in an estimate (2.6e-6 of its standard error) and 5.4e-9 in a standard
  error (1.7e-7 relative); path probability changes at most 9.4e-10.

The three-class derivative keys exceed the tolerance more often and by more than the binary ones,
consistent with the multinomial path's larger residuals and more frequent polish (three-class
witness: max KKT 1.6e-10, 28 of 99 penalties polished, against 6.5e-11 and 0 for binary).

**Totals.** 14,861 distinct keys replayed (14,128 plus 754, less the 21 rerun): no decision or
active-set flip; 1,451 REVISE (913 binary, plus 538 three-class from the rerun, which replaces
the first run's 4 three-class REVISE keys), all estimate or standard-error
changes in the derivative study. Largest changes in standard-error units: 2.6e-6 for an estimate
(three-class; binary 1.03e-6) and 1.7e-7 relative for a standard error (binary 1.0e-7).

Reading: these are rounding-scale changes, at most about three millionths of a standard error, with
every discrete decision exact. They are not a solver defect and not the decision-sensitivity the
replay looks for, so I classify them as explained and propose no code change. The technical
reference, the `CTMLE` docstring and `CollaborativeTMLEMethod` now state the measured bounds
(estimates within 8e-8, about 3e-6 of a standard error; standard errors within 6e-9). The
pre-declared tolerances stay as they were: the REVISE count is reported, not re-judged against a
looser bound. The plan's amendments table records the exceedance.

**Committed rows (plan step 2, acceptance review nit 6).** The replay's built-in arm reproduces the
committed derivative study rows (`tests/canonical/ctmle_derivative/property-replicates.parquet`,
13,597 property keys) within 5.3e-10 in the estimate (median 6e-16), from library drift since the
study ran. That noise floor is about half the declared estimate tolerance.

## Witnesses (fast suite and the glmstar CI job)

`tests/unit/test_l1_glmstar.py` (53 tests with glmstar installed; the glmstar-only ones skip in the
`tests` job and are required in the `glmstar` job through `CLEVERLY_REQUIRE_GLMSTAR=1`):

- keyword: unknown solver, strategies without an L1 path refuse, SurvivalCTMLE refuses, the facade
  passes the keyword to both engines, assessment cache keys read it, the built-in default records
  zero work, other strategies leave the fields empty;
- loader: missing package, release below 0.7.1, pre-release of 0.7.1, a stand-in `glmnet` module,
  the version parser, absent_class declared before glmstar loads;
- injected outcomes: each declared failure (nonconvergence, short_path, nonfinite, fatal, polish)
  falls back, warns and is recorded; an unexpected error is raised, not absorbed; exact starts are
  kept and moved starts polished; fallbacks recorded per branch;
- adapter: binary (unit and weighted) and three-class starts near optimal (KKT at most 1e-9 and
  2e-9, binary polish share at most 0.05); each binary mapping mutation caught; swapped multinomial
  axes raise; a glmstar interface error names the version; a class below glmnet's floor falls back
  or agrees; runs bitwise equal; paths agree with the built-in solver; the public lasso and
  derivative fits agree;
- edge cases (including quasi-separation and p > n) match the built-in solver to 1e-8 in
  probability, with any membership flip inside delta_active;
- positive control: at a penalty a hair below the null gradient, the entering coordinate's margin
  is inside delta_active, so the counter sees a boundary tie.

`tests/unit/test_ctmle_sequence_witness.py`: the solver-parametrized rows. Summary:
`lasso_fallback` and `derivative_fallback` fixtures, and a test that both record types print the
`l1_fallback` note with its reason.

CI: job `glmstar`, four rows (Linux locked and latest run the whole module plus the solver rows of
the sequence witness; Windows and macOS locked run the adapter, loader and keyword classes),
timeout 30 minutes, not a required check. Added CI minutes: to be read off the PR's first run and
stated in the PR.

## Implementation review remediation

| finding | remediation |
| --- | --- |
| 1 fallback recursion in the replay wrapper | wrapper clears `in_ctmle` around the original call; selftest "fallback: ok" |
| 2 judge rules | active-only near ties, different record counts REVISE; 7 positive controls |
| 3 margin pass coverage | plan amendment: unmeasured flips (final, patience, path) are REVISE; recorded in the plan |
| 4 docs overclaim | agreement claim reworded to "paths agree to the tolerance; selection and estimate agree except at near ties"; names the six fallback reasons |
| 8 fatal glmstar code | adapter reads `jerr`; `fatal` reason; RESULTS.md corrected |
| 9 stale positive bounds | bounds remeasured at 1e-18 and recorded in RESULTS.md |
| 10 derivative fallback summary | `derivative_fallback` fixture and note test |
| 14 CI details | job moved below `minimal-install`; `cygpath -w` on Windows; per-OS selection |
| 15 parser, wording, NaN residual, absent_class order, derivative DR pilot | all applied; DR pilot exclusion stated in the plan amendments |

| 5 delta witness and boundary control | edge cases check membership flips against delta_active; boundary positive control in the unit tests; risk and active-set near-tie controls (inside and outside delta) in `selftest.py` |
| 6 failure detection untested | injected nonconvergence, short_path, nonfinite and fatal outcomes, and the swapped-axes ValueError |
| 7 delta from binary pilot keys only | `fixtures.py` measures the binary, weighted, three-class and edge fixtures; `judge.py tolerances` takes the larger (three-class gradient 1.02e-10 sets delta_active) |
| 11 axis-swap tests `_kkt` | replaced by the injected `coefs_` axis swap |
| 12 loader identity, error context, cost | `hasattr(module, "LogNet")` in the identity check; interface errors name the glmstar version; `load()` cached. The optional early load at the start of `fit` was not added |
| 13 edge grids | `p_greater_than_n` drops penalty 0 from its grid (the review suggested ending at 1e-2 lambda_max); `quasi_separated_positive` added with a grid ending above 0 |

## Acceptance review remediation

| finding | remediation |
| --- | --- |
| 1 three-class records never captured | `replay.py` `_record` fixed; judge classes a missing record REVISE and the margin pass sends it to the replay; two selftest controls; margin pass and replay rerun on the three-class keys (section above): no flip |
| 2 explanation numbers and factors | standard-error-unit bounds replace the relative-change sentence; misspecification and polish factors named; three-class population reported separately; amendment row added to the plan. The optional perturbation control was not run |
| 3 rerun timeline and memory spike | timeline stated as it was; pooled 14-pair memory figure reported; contention attribution dropped; transient reported as unexplained (no diagnostic run) |
| 4 docstrings overclaim | `CTMLE` and `CollaborativeTMLEMethod` now say the estimate agrees to many digits, within 8e-8 in the replay |
| 5 final head and docs build | final head named; docs paragraph rewrapped; `sphinx-build -W` rerun on the final head |
| 6 committed rows | stated in the replay section |
| 7 absent_class without glmstar | stated in "Final head" |
| 8 "fits" | the reference says "study replicates" |

## Final head

The timing and the replay ran on `69d4eff`. The final head `eaf34f5` adds, under
`src/cleverly/learners/` and `estimators/ctmle.py`: the `fatal` reason (fires only when glmstar
returns `jerr > 0`, which on `69d4eff` fell back as `short_path` or raised), the `absent_class`
check before the import (same outcome when glmstar is installed; without glmstar, a path with an
absent class now falls back with a warning instead of raising the install `ImportError`, and the
next path raises it), the pre-release floor, the interface-error message,
`not residual <= KKT_TOLERANCE` (differs only for a NaN residual, unreachable because non-finite
starts fall back first), and docstrings. The later commits change only docs and docstrings
(`docs/technical-reference/collaborative-tmle.md`, the `l1_solver` text in `ctmle.py` and
`methods.py`). On every path glmstar solves, the heads run the same arithmetic, so the timing and
the replay carry over. No run in either set reported a fallback.

## Handoff checks on the final head

- `tests/unit/test_l1_glmstar.py` 53 passed; summaries, refusal codes, survival C-TMLE and the
  sequence witness 233 passed, 2 skipped (manifest predates the rebuild check); documentation links,
  prose and API 5,414 passed; mypy clean on the changed modules; ruff check and format clean.
- Prose check: no new findings; ledger unchanged (also after the replay sentence added to `docs/technical-reference/collaborative-tmle.md`).
- Docs build with `sphinx-build -W --keep-going` on eaf34f5: clean, no warnings; the glmstar, summary and documentation tests 5,484 passed; ruff clean.

## After merge

cleverly-tmle #726 merged 2026-11-20 03:2xZ as `4fca3008` on green CI (one Python 3.13 shard lost its
runner at about 50 minutes with no log and passed on its one re-run). Post-merge G1 on main: built-in
arm `961d28f` (main before the merge; the default path is unchanged by #726), glmstar arm
`4fca3008`, label `postmerge`, seed 541, 3 pairs: 1.306 (1.232 to 1.384; per pair 1.293, 1.341,
1.284), isolation true, every pair completed. Consistent with the acceptance 1.322.

Follow-up: K2d, a full algorithmic rewrite of the built-in L1 solver (Eric 2026-11-19, "queue a
bigger rewrite after"), its own plan, design review and any study regeneration it needs.
