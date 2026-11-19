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
  cleverly-tmle branch claude/project-thread-dowgzn, timed at 69d4eff, final head c457d68 /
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
  decision flip, 917 derivative keys REVISE on estimate or SE changes of at most 2.7e-8 and 2.9e-9,
  explained below.
Semantics: decision equivalence by replay (selected candidate, final step, patience stop, path,
  derivative penalties, active sets exact except near ties inside delta; estimates and standard
  errors inside the declared tolerances). Default path bitwise unchanged (no code on it changed).
Library/native decision: glmstar 0.7.1+ (GPL-2.0-only, Eric's choice 2026-11-18), optional extra,
  wheels for Linux x86-64, Windows amd64 and macOS arm64, CPython 3.11 to 3.14. Every declared
  glmstar failure falls back to the built-in path with a warning and a record field.
Verdict per component: K2c-2 READY, subject to the acceptance review accepting the explanation
  of the 917 REVISE replay keys.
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

Built-in arm main `2e52eb6`, glmstar arm `69d4eff` (the final head `c457d68` differs only on paths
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
while I ran niced pytest jobs on the same 4-core container. I declared a clean rerun
(`accept2.sh`, seeds 531 and 533) before running it, and its pairs are the acceptance pairs. The
first run agrees: G1 1.311 (1.296 to 1.327), N1 1.353 (glmstar faster). Its N1 memory cell had one
pair with a transient peak 185 MiB above the others (incremental 486 MiB against 303 MiB; end-of-
stage RSS equal), so its bound failed (upper 1.297); the other six pairs were +7.9 MiB, and the
clean rerun's seven pairs are all +7.7 MiB to +8.4 MiB. I read the spike as a sampling or allocator
transient in a contended run, not a property of the option; the acceptance review should judge it.
N3, G2 and the descriptive cells ran with the container otherwise idle.

Pilot (5 pairs each, not counted): G1 1.335 (1.310 to 1.360), N1 1.366, N3 2.27; each asked for 7.

## Decision equivalence (replay): 917 REVISE, explained, no decision flip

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

**The 917 REVISE keys.** Every one is the "estimate or standard error outside tolerance with no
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

Reading: these are rounding-scale changes (relative change at most about 3e-7 in an estimate and
1e-7 in a standard error) with every discrete decision exact. They are not a solver defect and not
the decision-sensitivity the replay looks for, so I classify them as explained and propose no code
change. The technical reference now states the measured bounds (estimates within 3e-8, standard
errors within 3e-9, largest in the derivative strategy at small penalties). The pre-declared
tolerances stay as they were: the REVISE count is reported, not re-judged against a looser bound.
The acceptance review decides whether this explanation suffices.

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

## Final head

The timing and the replay ran on `69d4eff`. The final head `c457d68` changes, under
`src/cleverly/learners/` and `estimators/ctmle.py`: the `fatal` reason (fires only when glmstar
returns `jerr > 0`, which on `69d4eff` fell back as `short_path` or raised), the `absent_class`
check before the import (same outcome, earlier), the pre-release floor, the interface-error
message, `not residual <= KKT_TOLERANCE` (differs only for a NaN residual, unreachable because
non-finite starts fall back first), and docstrings. On every path glmstar solves, the two heads
run the same arithmetic, so the timing and the replay carry over. No run in either set reported a
fallback.

## Handoff checks on the final head

- `tests/unit/test_l1_glmstar.py` 53 passed; summaries, refusal codes, survival C-TMLE and the
  sequence witness 233 passed, 2 skipped (manifest predates the rebuild check); documentation links,
  prose and API 5,414 passed; mypy clean on the changed modules; ruff check and format clean.
- Prose check: no new findings; ledger unchanged (also after the replay sentence added to `docs/technical-reference/collaborative-tmle.md`).
- Docs build with `sphinx-build -W --keep-going` on c457d68: clean, no warnings.

## After merge

To fill: post-merge G1 rerun on main.
