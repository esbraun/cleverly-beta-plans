# X106 part E acceptance packet

Format: the review procedure's acceptance packet. Raw records, scripts and hashes are in
[`evidence/2026-11-14/`](evidence/2026-11-14/); results are under `results/` there.

```text
Component / public entry point / owner:
  E1, adaptive TMLE working-model selection (estimators/atmle.py: _RLoss, select_working_model)
  through CausalStudy(...TrialWithExternalData...).identify(TrialATE).estimate("atmle"),
  both forms. Owner: cloud thread "Speed up adaptive TMLE model selection" (Opus 5.5 medium).
  E2, compiled lasso solver: gate only.

Baseline revision / candidate revision / evidence directory:
  baseline cleverly-tmle ace81996 (main at branch cut; main 8343f257 after release 0.2.6 has
  no change to estimators/atmle.py or _working_basis.py). Candidate b560dcbc for every
  measurement. The PR head adds 63899ba9, comments, a docstring and tests only (no executable
  change in atmle.py; the review procedure's result-neutral case). Evidence:
  rows/X106/E/evidence/2026-11-14/.

Claim: optimization acceptance (E1); E2 not pursued.

Mode: equivalent implementation, bitwise (plan section 2.1, M1 route (a)).

Scope: cell A (assessment fixture, form="cv") at 10k, 100k, 300k, 1m; W (8 covariates, 77 and
  154 dictionary columns) at 100k; P (form="pooled") at 100k; D (2.4% events, near-collinear
  W5, one coordinate-descent fallback) at 100k. GLM binomial outcome, LogisticRegression
  treatment, n_folds=3, default inner folds and working basis, random_state 20261114, threads 1.
  Exclusions: other outer or inner fold counts, controls_only, force_arm (bitwise witnesses
  only, no timing claim).

Plan/design review: rows/X106/E/design-review.md, Opus 5.5 medium subagent. Rev 1 E1 REVISE
  (16 findings), rev 2 E1 REVISE (R1 to R7), rev 2.1 E1 READY (N1 to N4 adopted before any
  pilot). E2 READY as a gate throughout. Order (R7): E1 was implemented while the plan was in
  review; no acceptance run started before READY.

Measurement: fresh subprocess per run, stage markers, estimate() wall time, fit-stage
  incremental peak from VmHWM after a clear_refs reset, whole-process peak as the larger VmHWM
  reading; RSS poller guard (0.5 s, process tree) and wall budget per process. Arms isolated by
  worktree PYTHONPATH, clean-tree and module-hash checks, sentinel. Alternating pairs; 5-pair
  pilot per cell; 7 acceptance pairs per cell from the pilot rule; 95% t-bounds on the mean
  paired log ratio. No run was retried; none failed, timed out or hit a guard.

Acceptance limits: gain (estimate wall time, baseline over candidate, lower 95% bound) >= 2.0
  for A 100k, 300k, 1m, W, P; wall limit (candidate over baseline, upper bound) <= 1.10 or mean
  difference <= 0.05 s for A 10k and D; incremental fit-stage memory ratio upper bound <= 1.05
  or mean difference <= 20 MiB, every cell; every pair matched with equal output hashes.
```

## Results

Acceptance pairs, 7 per cell. 10k and 100k ran in the part thread (`results/accept-summary.jsonl`);
300k and 1m ran in the runner thread "Run adaptive TMLE timing comparison" on a separate 4-core
cloud machine (`results/accept-A-large-summary.jsonl`, plans branch `claude/x106-e-runner` at
`4b4b7ec8`). Every record shows its arm's head, sentinel, worktree and threads at 1.

| cell | n | fit s, baseline | fit s, candidate | ratio | 95% bounds | fit-stage MiB, base / cand | whole-process MiB, base / cand | verdict |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| A | 10k | 3.53 | 1.73 | 2.04 | 1.90 to 2.18 | 55 / 45 | 301 / 291 | pass (wall limit) |
| A | 100k | 55.07 | 11.61 | 4.75 | 4.52 to 4.99 | 478 / 378 | 742 / 641 | pass |
| P | 100k | 29.75 | 5.70 | 5.23 | 4.86 to 5.62 | 600 / 487 | 864 / 750 | pass |
| D | 100k | 79.43 | 16.72 | 4.75 | 4.51 to 5.01 | 608 / 508 | 873 / 774 | pass (wall limit) |
| W | 100k | 149.84 | 32.82 | 4.57 | 4.45 to 4.69 | 981 / 793 | 1,257 / 1,069 | pass |
| A | 300k | 256.9 | 53.7 | 4.78 | 4.55 to 5.02 | 1,286 / 1,055 | 1,592 / 1,360 | pass |
| A | 1m | 985.0 | 195.0 | 5.06 | 4.77 to 5.37 | 4,211 / 3,434 | 4,646 / 3,869 | pass |

The fit-stage memory ratio (candidate over baseline) is 0.79 to 0.84 in every cell, below the
1.05 limit (0.82 at 300k and 1m); the upper bounds are in the summary files. At 1m the
whole-process peak falls from 4.5 GiB to 3.8 GiB. Pilot verdicts (`results/pilot-summary.jsonl`)
do not count: the pilots ran without `--gain`, so their `cell_verdict` reads fail for the gain
cells by construction (implementation review finding 8).

Public-call effect versus kernel effect: the six selection calls at 100k fell from 55.2 s to
8.6 s (exploratory, section 1 of the plan); the public fit fell from 55.1 s to 11.6 s. The
remainder is nuisance fitting, the dictionary, `_RLoss` construction and per-penalty
`O(n * J)` products, which E1 leaves in place.

## Semantics

- Output hashes (estimate, SE, influence curve, every selection's columns, risks, coefficients
  and penalty, passes, convergence, epsilons) equal between arms in all 49 acceptance pairs and
  all 25 pilot pairs.
- Frozen-baseline check (`results/frozen-reference-check.log`): the test file of `2c0de296`,
  which held a verbatim copy of the baseline code, passes against the candidate (30 tests), and
  all 18 captured selection calls of cells A, W and D at 100k are bitwise equal.
- Fast-suite tests at the PR head: 31 tests in `tests/unit/test_atmle_selection_equivalence.py`
  (exact oracle from the public helpers, path oracle from `_lasso`, risk tie, KKT refusal,
  mutation controls, work and memory guards, public fit against the oracle).
- The implementation review's independent replay: 42 configurations including `k = 0`, 87
  values, bitwise.
- Study impact: none. Bitwise, so no study regenerates (plan 2.4). The spot replay
  (`results/study-replay.json`) refit replicate 0 of every scenario of `adaptive-tmle-trial`
  (17 rows) and `adaptive-tmle-selective` (2 rows) at both arms: every result column is bitwise
  equal, no replicate lost. The replay's console log was lost when a plans-repo rebase replaced
  the file mid-run; the per-arm outputs survived and were compared with the script's own code.
  The selective candidate ran at `b560dcbc` (the worktree moved from `ae9330fc` mid-run;
  `src` is identical between the two).

## Library and native decision

E2 not pursued. Post-E1 profiles at 100k (`results/profile-candidate-{A,W}-100000.txt`):
`_lasso` is 9.4% (A) and 6.4% (W) of the profiled fit, below the 20% gate. No dependency and no
native code.

## Verdict per component

- **E1: READY.** Every cell passes its declared limits: A at 10k, 100k, 300k and 1m, P, D and
  W (implementation review: READY). The claim covers these configurations only.
- **E2: not pursued** (gate not met).

## Rollback and follow-up

One revert of the E1 commits restores the baseline; no option or fallback exists. Merged as
cleverly-tmle #691 (main `b2cc2573`). After merge, one 100k run of cell A on main gave the same
output hash as every acceptance run and a fit of 10.4 s (`results/postmerge-A-100k.jsonl`). Unmeasured:
fold-count and `controls_only` timing, and `n` beyond 1m.
