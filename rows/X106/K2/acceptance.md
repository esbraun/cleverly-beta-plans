# X106 part K2 acceptance packet (K2a, K2b)

Plan: [comparison-plan.md](comparison-plan.md) rev 2.1 with the rev 2.2 text corrections. Reviews:
[design-review.md](design-review.md) (review 1 REVISE, review 2 READY for K2a and K2b),
[implementation-review.md](implementation-review.md) (MERGE AFTER FIXES for both, remediation
recorded there), [acceptance-review.md](acceptance-review.md) (ACCEPT for both; 5 minor and 6 nit
findings, closed below). Evidence: `evidence/2026-11-18/` (`results.jsonl`, `pilot.log`,
`accept.log`, `bitwise.log`, `bitwise.log.first`, `bitwise3.log`, `desc2.log`, `kernel.log`,
`environment.json`, harness `child.py`, `drive.py`, `stats.py`, `kernel.py`, scripts `pilot.sh`,
`accept.sh`, `bitwise.sh`, `bitwise3.sh`). Harness sha256 values are in `environment.json`.

## Procedure block

```text
Component / public entry point / owner: C-TMLE candidate search, CTMLE.fit (greedy, ordered,
  discrete, lasso, learners, derivative, outcome adaptive); owner the cloud thread "Speed up C-TMLE
  candidate search".
Baseline revision / candidate revision / evidence directory: main 70ccd44 / K2a 075ac8b (branch
  claude/project-thread-dowgzn), K2b 20afa1a on K2a (branch claude/x106-part-k2b) /
  rows/X106/K2/evidence/2026-11-18/.
Claim: optimization acceptance (K2a); additive record fields with no timing claim (K2b).
Mode: K2a equivalent implementation (bitwise); K2b equivalent on every existing output, plus three
  new count fields on CTMLESelection and one summary header row.
Scope: greedy n = 10k, 100k, 300k, 1m; lasso default grid 100k; greedy p = 10 and three arms at
  100k; 14 untimed strategy cells at 2k. GLM(binomial) outcome, LogisticRegression(max_iter=1000)
  treatment, data seed 20261114, fixed random_state. Exclusions: the penalized L1 path (K2c).
Plan/design review: Opus medium subagents. Review 1 REVISE (4 major, 7 minor, 2 nit, all adopted
  in rev 2); review 2 READY. Implementation review MERGE AFTER FIXES, remediated.
Measurement: stage fit = CTMLE.fit; fresh subprocess per arm, PYTHONPATH=<worktree>/src, imported
  path and sentinel isolation; threads at 1; paired, arm order from the stated seed; plan 2.2
  pair rule from a 5-pair pilot; 95% t bounds on the paired log ratio.
Acceptance limits: A1 lower bound at least 1.10; N1 wall upper bound of candidate / baseline at
  most 1.10; N1 incremental stage RSS at most 1.05 (20 MiB floor); every digest equal.
Results: below. Public-call effect 1.24 at 100k against a kernel effect of 22x on the lookup
  itself (0.2466 against 0.011 us per row, kernel.log); the lookup was about a fifth of the fit.
Semantics: bitwise digests (estimates, influence curves, inference, every CTMLESelection field
  except K2b's three, selected mechanism, targeting outcome); unit witnesses below. Study impact
  none.
Library/native decision: NumPy only, no new dependency. The compiled glmnet accelerator is K2c,
  planned separately after Eric's decision.
Verdict per component: K2a READY, K2b READY.
Rollback / follow-up owner, trigger and next checkpoint: each subpart reverts alone (K2a
  af93f88 + 075ac8b; K2b ae7de2b + 20afa1a). Owner of the post-merge A1 rerun: the implementing
  thread; trigger: each merge to main; checkpoint: the rerun recorded under "After merge" below,
  before the progress line is written.
```

## K2a: verdict READY

| cell | rule | label, seed | pairs | ratio (baseline / K2a) | 95% bounds | outcome |
| --- | --- | --- | ---: | ---: | --- | --- |
| A1 greedy 100k | lower bound at least 1.10 | accept 411 | 8 (pilot asked 8) | 1.241 | 1.222 to 1.260 | PASS |
| N1 greedy 10k, wall | upper bound of K2a / baseline at most 1.10 | accept 413 | 7 (pilot asked 7) | 1.127 (K2a faster) | K2a / baseline at most 1 / 1.073 = 0.932 | PASS |
| N1 greedy 10k, incremental stage RSS | K2a / baseline at most 1.05 (20 MiB floor) | accept 413 | 7 | K2a / baseline 0.996 | upper 1.003 | PASS |
| D1 greedy 300k | descriptive | desc 421 | 3 | 1.245 | 1.234 to 1.255 | |
| D2 greedy 1m | descriptive (assessment's 120 s timeout cell) | desc 422 | 3 | 1.230 | 1.178 to 1.285 | median 115.0 s to 94.1 s; incremental RSS about 2,085 MiB (2.04 GiB) both |
| D3 lasso default grid 100k | descriptive | desc 423 | 3 | 1.235 | 1.181 to 1.291 | |
| D4 greedy p = 10, 100k | descriptive | desc 424 | 3 | 1.223 | 1.159 to 1.291 | |
| D5 greedy three arms, 100k | descriptive | desc 425 | 3 | 1.177 | 1.149 to 1.207 | |

A1 acceptance medians: 11.91 s to 9.59 s; whole-process peak RSS 470 MiB in both arms. N1
whole-process peak: 273 to 274 MiB in both arms.

Pilot (5 pairs each, seeds 401 and 403, not counted): A1 1.231 (sd of log ratio 0.043, pairs
needed 8; medians 11.86 s to 9.60 s); N1 1.151 (pairs needed 7).

Kernel (`kernel.py` on the K2a worktree, 100k rows, binary arms): the per-row comprehension takes
0.2466 us per row (24.66 ms per call), `columns_for` 0.011 us (1.10 ms), equal output. This
repeats review 1's figure; it was run after acceptance, not in the pilot as review 2 asked.

Bitwise: every timed pair above has equal digests. Untimed cells at 2k, one pair each, 14 cases:
greedy, greedy with `patience=1`, ordered (logistic and partial correlation preorders), discrete,
lasso (default grid and `(0.1, 0.01)`), learners, derivative, outcome adaptive (shared and per-arm
designs), three-arm greedy, greedy with weights and missing outcomes (in sample, `delta=`), greedy
without penalty.

- `bitwise3` (seed 432, baseline against K2a alone): 14 of 14 equal, isolation true in all.
- `bitwise2` (seed 431, baseline against K2b, which contains K2a): 14 of 14 equal. Its K2b arm
  ran with the stale K2b sentinel (see K2b below), so isolation there rests on the K2a code hash,
  which differs from the baseline in every pair.
- `bitwise` (seed 431, the first run, before the harness fix, K2b at `ae7de2b`) is kept: its
  weights-with-missing-outcomes cell failed on both arms for the harness reason the implementation
  review found, and the other 13 were equal.

Fast-suite witnesses: `tests/unit/test_ctmle_search_speed.py` (15 tests): `columns_for` against
the per-row lookup on every input class, the error text, mutation controls (sorted position,
last match on duplicate arms), the treatment-risk formula bitwise, and the work guard on greedy,
derivative and shared-design outcome-adaptive fits (zero per-row lookups at n = 1,000 and 2,000;
the baseline makes 19,000, 1,000 and 1,000; the positive control counts at least n).

Study impact: none (bitwise).

## K2b: verdict READY

- No timing acceptance (integer counters). Descriptive 10k, K2a against K2b, 3 pairs each:

  | label, seed | ratio (K2a / K2b) | 95% bounds | isolation flag | digests |
  | --- | ---: | --- | --- | --- |
  | `desc` 426 | 1.000 | 0.875 to 1.144 | false (stale sentinel) | equal |
  | `desc2` 427 | 0.985 | 0.917 to 1.059 | true | equal |

  The `desc` run's harness still looked for the pre-rename field `candidates`, so the K2b sentinel
  read false in both arms. The imported paths and the differing K2a code hashes show the arms were
  isolated; the cell was rerun as `desc2` after the sentinel fix, and the two agree. The same stale
  sentinel applies to `bitwise2`'s K2b arm. Seeds 426, 427 and 432 were added after rev 2.1 (rev
  2.2 note in the plan); the `desc2` command is recorded in `accept.sh`.
- Witnesses: `tests/unit/test_ctmle_search_counts.py` (10 tests): hand count of the analysis
  branch, per-branch equality with independent wrappers (selector creation order), the cache-hit
  mutation control, patience, lasso under patience, logistic preorder, discrete, learners with
  `PropensityArrays`, repeats (first draw), counters made inert leave every other field bitwise, and
  the summary row. A mutant reversing the fold order fails 7 of 10.
- Docs: technical reference paragraph; prose check has no new finding, ledger unchanged.

## Handoff checks on the final heads

- `20afa1a`: the two witness files (25 tests) and `tests/unit/test_ctmle*.py`, summary,
  serialization and prose tests pass (4,011 passed, 4 skipped; acceptance reviewer's run).
  `sphinx-build -W --keep-going` (the `nox -s docs` command) on the K2b worktree at `20afa1a`: build succeeded, no warnings. K2a changes no document beyond the roadmap row (`e2ec2c1`, prose tests 25 passed).
- `075ac8b` (K2a head `e2ec2c1` after the roadmap row, PR esbraun/cleverly-tmle#718): `test_ctmle_search_speed.py` passes (15).
- The fast suite (`pytest -q -n auto --dist loadgroup`) is not run in the cloud container by
  project rule; it is the CI run on each PR, recorded under "After merge".

## After merge

Rerun A1 once on main (`drive.py greedy 100000 3 postmerge --arms base,main`, with a `main`
worktree at the merge commit and `base` pinned to the merge's parent) and record it here. Both
subparts are bitwise, so a digest equal to the acceptance records confirms the merge. Main moved
to `543c874` (#713, survival only) after `70ccd44`.

K2a post-merge (2026-11-18, PR #718 merged as `ddccec2`; `base` pinned to its main parent
`f1f30e8`; label `postmerge`, seed 441, 3 pairs, `postmerge.log`): ratio 1.246 (1.163 to 1.334),
isolation true, and every digest equals the acceptance digest `f84bf300…` in both arms. The merge
is confirmed. CI on #718 passed all 25 checks, including the fast suite on 3.11 to 3.13.

K2b post-merge (PR #719 merged as `1231ef9`; `main` = `ddccec2`, `main2` = `1231ef9`; label
`postmerge-k2b`, seed 442, one pair each at 10k, `drive_postmerge_k2b.py` = `drive.py` with the
component forced to K2b, `postmerge-k2b.log`): greedy, lasso and ordered digests equal, isolation
true. CI on #719 passed every check.

