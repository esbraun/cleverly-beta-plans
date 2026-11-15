# X106 part A acceptance review

Reviewer: Opus acceptance-review subagent, 2026-11-14, independent of the implementer's context.
Reviewed: [acceptance packet](acceptance.md), [comparison plan rev 2.2](comparison-plan.md),
`evidence/2026-11-14/` (results.jsonl, drive.py, child.py, stats.py, sentinels.json, logs), and the
code diff `git diff 1285f5f6 33e34354` in cleverly-tmle (baseline `ace81996`, candidate `33e34354`).
Procedure: `external-review/scaling-assessment-2026-11-14/review-procedure.md`, "Acceptance packet
and reviewer verdict" and the before-merge confirmations.

## Verdict

| component | verdict | basis |
| --- | --- | --- |
| A1 | **READY** | 14.5x [13.4, 15.7] at the 100k acceptance cell; controls pass; bitwise incl. nonzero witness |
| A2 | **READY** | bitwise simplification, no speed claim; three fixtures bitwise |
| A3a | **READY** | kernel 4.29x [3.91, 4.71]; public and 10k nonregressions pass; bitwise |
| A4 | **REVISE** (split out) | memory claim and semantics pass; the declared time nonregression (1m) is unresolved and its replacement cell was chosen after the miss with its pilot already seen (M1) |

Counts: 0 blocker, 1 major, 4 minor, 3 nit. A1, A2 and A3a can merge without A4: A4 is one
function in `data/validate.py` and the comparison plan's rollback is per function.

## What was checked and confirmed

- **Numbers (1).** Every cell of the packet's results table was recomputed from `results.jsonl`
  (pair counts, arm means of the stage seconds, geometric-mean paired ratio, 95% t interval of the
  mean paired log ratio, acceptance-only pairs). All match to the printed precision: A1 3.402 /
  0.235, 14.52 [13.40, 15.73]; saturated c/b upper 1.045; 10k c/b upper 0.370; 300k 66.7 [55.7,
  79.9]; 1m 207.4 [193.2, 222.6]; A2 0.065/0.031/0.056 vs 0.042/0.031/0.030, 300k 46.43 vs 21.52
  (2.16); A3a 0.769 / 0.180, 4.29 [3.91, 4.71]; tied 2.79, all tied 3.66; public 2.643 / 1.339,
  c/b upper 0.552; 10k c/b upper 0.510; A4 tracemalloc 325.2 vs 180.3 MiB (deterministic to the
  byte for base, to tens of bytes for candidate, in both `trace` and `trace-r2`); RSS 838 to 853
  vs 851 to 859 MiB; 1m c/b 1.017, upper 1.213; 100k p=100 c/b 0.889, upper 0.987; 10k c/b 0.815,
  upper 0.906; rev 1 one pair 0.221 vs 0.360 (0.615). No mismatch.
- **Nothing removed (2).** 320 runs = 160 pairs; the logs hold 58 (pilot) + 62 (accept) + 14
  (accept2) + 26 (accept3) = 160 pair lines; `pilot.sh` and `accept.sh` declare 58 and 62. Every
  run has `reason = completed`, return code 0, and both arms in every pair. No timeout, guard,
  refusal or failure exists to hide.
- **Isolation (4).** Every run's imported path is under its arm's worktree; every component's
  sentinel differs between base and candidate; each run's sentinel equals its arm's (base, or
  candidate rev 1 `802a65cd` / rev 2 `33e34354` for A4; A1, A2, A3a sentinels are identical across
  the two candidate heads, as the packet says). All 320 `isolation_ok` are true, and the recomputed
  check agrees.
- **Thresholds (3), A1/A2/A3a.** Limits in the packet equal the plan's (A1 lower >= 1.5, saturated
  <= 1.05 with 0.05 s floor, A3a kernel lower >= 2, public <= 1.02, 10k <= 1.10). Pair counts
  follow the 2.2 rule from the pilots (A1 100k 7, A1 10k 7, A3a kernel 8, public 1m 7, public 10k
  7), except the saturated control (m1).
- **A1 witness.** Both arms set `constant_arm_cell_plugin` on `cate_projection[W1[2.0]]` and the
  digests agree.
- **A4 code (5).** `33e34354` keys `seen` by `hash(bytes)` (an `int`) mapping to a list of kept
  column indices, and confirms each candidate by comparing the full bytes of the kept column,
  rebuilt on demand. Equal bytes give equal hashes, so the first kept column with identical bytes
  is always in the list searched; a collision only costs an extra comparison. The logic is
  therefore exactly the baseline's "bytes already seen" test, with the same keep order, and
  non-finite input is refused earlier, so NaN payloads never reach it. Memory: the dict retains
  only ints and index lists; each column's `bytes` object (8n) and its contiguous copy are
  transient, and at most one more column's bytes exist during a confirmation. Per-process hash
  randomization (`PYTHONHASHSEED`) changes only which ints are keys, never which columns match or
  the output order; it also denies a crafted-collision slowdown. I ran `check_covariates` from both
  worktrees on 300 random matrices (signed-zero columns, constants, binary and copied columns,
  including 25 all-dropped refusals) with `PYTHONHASHSEED` 0, 1 and 12345 on the candidate: the
  pickled kept bytes, shapes, retained and dropped names, warning texts and refusals are identical
  to the baseline's in all three.

## Findings

### Major

**M1. A4 time nonregression: the rev 2.2 cell move is a post hoc threshold change, so A4 is
REVISE, not READY.** The timeline from file times and log order:

1. `accept.sh` (started about 20:40) ran the rev 2 pilots first, including `a4:100 100000 5
   stress-r2` (seed 5): c/b 0.961, upper 1.145, which the 2.2 rule sizes at 26 pairs.
2. The rev 2.1 acceptance cell, 1m p = 20, ran 7 pairs (`accept2.log`, written by 20:47:23):
   upper 1.213 against 1.15.
3. Rev 2.2 was written at 20:48:05, the same timestamp tick as the creation of `accept3.log`,
   which holds exactly 26 pairs at 100k p = 100 (order seed 19).

So the plan text is accurate that rev 2.2 preceded the 26 acceptance pairs, and both earlier
results are kept and stated. But the replacement cell was selected after the declared cell missed,
and with that cell's favorable pilot already in hand. The procedure requires that "thresholds
stayed declared"; a limit applied to a configuration picked after the result is known does not
meet that, however the run that follows is sized. The stated reason also cuts the other way: rev
2.1 moved this cell from 100k to 1m because 1m is less noisy (design review 2, finding 28), and the
data agree (paired log SD 0.19 at 1m, 0.26 at 100k p = 100). p = 100 is a declared stress
dimension, not the declared nonregression configuration (p = 20). The packet itself marks the 1m
cell "REVISE: unresolved by noise", and READY requires the scoped claim to meet its performance
limits, so a READY verdict with a REVISE cell is inconsistent with the procedure.

The evidence does not suggest a real regression (point estimate c/b 1.017 at 1m; the rev 2 1m
pilot read 0.689; 100k p = 100 reads 0.889 with upper 0.987), so this is REVISE, not BLOCKED.
Recommendation: split A4 out of the part A merge; merge A1, A2, A3a. To close A4, declare now
(before any run) one of:

- **Redesign the 1m p = 20 measurement** (the 2.2 rule says REVISE above 30 means redesign): for
  example, time `from_arrays` k times per subprocess and take the per-run median, or pin each
  child to one CPU; run a fresh 5-pair pilot, size n by the rule (at most 30), and judge upper
  bound <= 1.15 on fresh pairs. At about 3 s per run this costs minutes.
- **Or redeclare the limit** with an absolute floor, as the other components' time limits carry
  (for example 0.05 s), before a fresh run at 1m p = 20.

Keep the 100k p = 100 result as a stress cell (pass), not as the nonregression verdict. The memory
claim (145 MiB less traced, deterministic) and the semantics stand and need no rerun.

### Minor

**m1. Pair counts that depart from the 2.2 rule are not disclosed.** Recomputed from the pilots
with the rule as `stats.py` implements it (nonregression oriented c/b):

| cell | pilot | rule asks | run |
| --- | --- | ---: | ---: |
| A1 saturated 100k (<= 1.05) | c/b 1.003, SD 0.042 | 35 (> 30: REVISE by rule) | 7 |
| A4 1m p = 20, rev 2 (<= 1.15) | c/b 0.689, SD 0.198 | 9 | 7 |
| A4 10k, rev 2 (<= 1.10) | c/b 0.892, SD 0.150 | 22 | 7 |

The saturated control and the A4 10k control still pass robustly through their 0.05 s floor (the
upper bound adds at most 0.011 s to a 0.245 s stage, and the A4 10k stage is about 3 ms), so no
verdict changes; the formula ignores the floor. The A4 1m cell was undersized before it missed,
which M1's redesign should avoid. State each deviation and the floor argument in the packet.

**m2. Rev 1 A4 results are kept in the raw data but not all listed in the packet.** Under
candidate `802a65cd` (blake2b): 1m 5-pair pilot c/b 0.980 (upper 1.084); 10k 5-pair pilot c/b
1.30 (upper 1.86; "REVISE, pilot above threshold" by the rule); 3 trace runs (same 180.3 MiB
peak); a dup bitwise pair. Only the 100k p = 100 single pair is in the table and rev 2.2 note. The
procedure asks for every cell and status; add a row group "rev 1 (superseded)".

**m3. Reproducibility gaps.** The commands behind `accept2.log` and `accept3.log` are not in a
script (the order seeds 17, 18, 19 are recoverable only by matching the recorded orders);
`environment.json` still names candidate `802a65cd`. Add the commands and update the candidate.

**m4. Plan 2.2 small-data memory nonregression is not reported.** Plan 2.2 sets incremental stage
RSS at 10k <= 1.05 with a 20 MiB floor, and the comparison plan inherits "plan 2.2 limits" for each
10k control. A1 10k is measurable and passes (about 7.0 vs 6.4 MiB). A3a and A4 10k stages have 0
to 2 parent samples and must be reported as "under-sampled", as the plan (29) requires, rather than
omitted.

### Nits

**n1.** The A4 `dup` fixture copies columns 0 to 4 into the last five and then overwrites columns
0 and 1 with the signed-zero pair, so it has 3 duplicates, not the plan's 5. It still exercises
duplicates and the signed-zero pair.

**n2.** The A4 harness digest covers stored covariate bytes and names but suppresses warnings, so
warning text (a declared semantic) is covered only by unit tests and this review's 300-case check.

**n3.** Incremental stage RSS in the same runs does show the A4 saving (about 318 to 184 MiB at 1m
p = 20; about 150 to 78 MiB at 100k p = 100). Reporting it beside tracemalloc would make the
packet's whole-process RSS note less likely to be read as "no memory effect".

## Before-merge confirmations (procedure)

- Raw evidence reproducible: yes for A1, A2, A3a (scripts, seeds, environment); A4 needs m3.
- No failures silently removed: confirmed (2).
- Thresholds stayed declared: yes for A1, A2, A3a; **no for A4's time nonregression** (M1).
- Every exception has an owner: the A4 time cell needs one (owner: the implementing thread),
  trigger "declared 1m p = 20 nonregression rerun", checkpoint before A4 merges.
- Isolated revert path: per function, as stated; A4 can be withheld without touching A1 to A3a.
