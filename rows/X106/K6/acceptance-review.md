# X106 part K6 acceptance review

Reviewer: Opus acceptance-review subagent, 2026-11-15, independent of the implementer's context.
Reviewed: [acceptance packet](acceptance.md), [comparison plan rev 2.1](comparison-plan.md),
[design review](design-review.md), [implementation review](implementation-review.md),
`evidence/2026-11-15/` (results.jsonl, pilot.log, pilot2.log, accept.log, child.py, drive.py,
stats.py, accept.sh, pilot.sh, sentinels.json, profile.py, environment.json), and the code diff
`git diff b2cc2573..4c62d410` in cleverly-tmle (branch `claude/x106-part-k6`). Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`, "Acceptance packet and
reviewer verdict" and the before-merge confirmations; plan `rows/X106/plan.md` sections 2 and 3.11.

## Verdict

| component | verdict | basis |
| --- | --- | --- |
| K6a Mammen fill | **REVISE** (evidence only; no code change, no timing rerun) | timing limits all pass: kernel 1.75 [1.52, 2.02], public 100k 1.84 [1.75, 1.94], 10k c/b upper 0.555, 10k RSS c/b upper 1.005. But the declared public-cell band witness (critical value and band limits, bitwise) was not recorded, and the packet says it was (M1) |
| K6b Rademacher fill | withdrawn before implementation (design review 1, finding 1) | not changed; recorded as below practical threshold |

Counts: 0 blocker, 1 major, 5 minor, 3 nit.

M1 is closed by a digest change and a rerun of the untimed 10k cells, which takes a few seconds per
cell. I ran the equivalent check myself (below) and every band was bitwise, so I expect the rerun to
pass and K6a to become READY with no change to the code or the timing results.

## What was checked and confirmed

- **Numbers (every row of the Results table).** Recomputed from `results.jsonl` with `stats.py`
  and an independent script (arm means of the stage seconds, geometric-mean paired ratio, 95% t
  interval of the mean paired log ratio, acceptance pairs only). All match to the printed
  precision:

  | cell | pairs | baseline mean s | candidate mean s | recomputed ratio [95% CI] |
  | --- | ---: | ---: | ---: | --- |
  | kernel 40 x 100k, accept | 7 | 0.0286 | 0.0164 | 1.752 [1.519, 2.020], sd log 0.154 |
  | public 100k, accept | 7 | 8.617 | 4.680 | 1.844 [1.755, 1.937], sd log 0.053 |
  | public 10k, accept | 7 | 0.818 | 0.443 | 1.845 [1.802, 1.889], c/b upper 0.555 |
  | public 300k, descriptive | 3 | 24.45 | 12.73 | 1.921 [1.808, 2.041] |
  | public 1m, descriptive | 3 | 88.13 | 51.29 | 1.721 [1.536, 1.928] |
  | point band, bitwise | 1 | 0.932 | 0.474 | 1.965 |
  | clustered band, bitwise | 1 | 0.124 | 0.091 | 1.362 |
  | `EffectCurve.band` (band stage), bitwise | 1 | 0.176 | 0.095 | 1.858 |

  10k incremental stage RSS: baseline 37.22 to 37.35 MiB over the 6 sampled runs (pair 0's
  baseline has 2 samples and is correctly reported as under-sampled), candidate 37.22 to 37.51 MiB;
  paired c/b over the 6 complete pairs 1.001, upper bound 1.005, under the 1.05 limit before the
  20 MiB floor is needed. Whole-process peak RSS: 300 MiB at 100k in both arms, 343 to 350 at 300k,
  604 to 631 at 1m (n2). Pilot figures in the notes also match: kernel `pilot` 1.31 to 1.90,
  `pilot2` 1.76 to 1.97, public 100k pilot 1.71 [1.63, 1.79], 10k pilot 1.79.
- **Nothing removed.** 100 runs = 50 complete pairs: pilot 15, pilot2 5, accept 21, descriptive 6,
  bitwise 3. `pilot.sh` and `accept.sh` declare 15 and 30 pairs, and the extra 5 are `pilot2`
  (m3). Every run has `reason = completed`; no timeout, guard, refusal or failure exists.
- **Isolation and sentinels, every run.** All 100 `isolation_ok` are true. Every baseline run
  imported `/tmp/claude-0/wt/k6base/src`, recorded HEAD `b2cc2573` and sentinel `57d9f24c…`; every
  candidate run imported `/tmp/claude-0/wt/k6cand/src`, HEAD `dadd9ea7`, sentinel `ec7e8ec5…`.
  I recomputed the `_fill_multipliers` code hash from both worktrees and from the branch checkout:
  base and candidate match `sentinels.json`, and the later heads carry the candidate's sentinel
  (`git diff dadd9ea7 4c62d410 -- src` is empty).
- **Order seeds.** Every cell's recorded arm orders equal those drawn from its declared seed (51,
  53, 55, 56, 61, 63, 65, 66, 67, 68), so the orders were not chosen by hand.
- **Bitwise, every pair.** The base and candidate digests agree in all 50 pairs (pilots included),
  and each cell has one digest across all its pairs. What the public digest actually covers is M1.
- **Limits fixed before runs.** Rev 2's limits (kernel lower >= 1.5, public 100k lower >= 1.25,
  10k upper <= 1.10 with 0.05 s floor, plan 2.2 RSS) equal the packet's. File times: design review
  00:06:09, harness and `pilot.sh` 00:12:49 to 00:13:13, `pilot.log` 00:15:25, `pilot2.log`
  00:16:06, rev 2.1 and `accept.sh` 00:16:16, `results.jsonl` last write 00:28:32. Rev 2.1 changed
  no cell, limit or acceptance seed.
- **Pilot pairs excluded.** `stats.py` filters on `label`, and every acceptance figure uses the
  `accept` pairs only. Pair counts follow the 2.2 rule: kernel 7 from `pilot2`, public 100k 7 from
  its pilot, 10k 7 (recomputed from the 10k pilot against 1.10).
- **Rev 2.1 is a legitimate pre-acceptance change, not cell-shopping.** The first kernel pilot
  started from `pilot.sh` (00:13:13) while the implementation review was still running (its file
  was written at 00:13:43, and it records 600 fuzz fills plus 40 x 100k fills), so the stated
  overlap is consistent with the timestamps. Rev 2.1 re-ran only the pilot, kept both pilots,
  and left the cell, limit and acceptance seed alone. A re-run pilot can only change n. A smaller n
  widens the acceptance interval and makes the lower-bound test harder to pass, so re-running the
  pilot could not bias the verdict toward acceptance. The first pilot's rule result (60 pairs,
  REVISE under 2.2) is disclosed. See m1 for what the acceptance spread says about the overlap
  explanation.
- **Kernel cell's post-hoc spread does not change the verdict.** The declared rule reads the lower
  bound over the declared 7 pairs: 1.519 >= 1.5. All 7 per-pair ratios exceed 1.38 (median 1.77).
  The rule sizes n from the pilot. It has no step that re-sizes n from the acceptance pairs. The
  extra spread is in the candidate arm (coefficient of variation 0.14, against 0.04 for the
  baseline; slow candidate runs of 17.3, 18.5 and 20.2 ms against 14.1 to 15.3), so the true
  ratio is likely nearer pilot2's 1.88 than the acceptance mean. The public 100k cell, which the
  band dominates and which is the user-facing claim, has a narrow interval. The packet's framing
  of this is m1.
- **Code.** One branch of one function: two lines replaced and a comment added. The Rademacher and
  normal branches, the constants, the threshold and the draw are unchanged. Exactness (both
  `LOW - HIGH` and `(LOW - HIGH) + HIGH` exactly representable; `-0.0 + HIGH == HIGH`) is pinned
  with `Fraction` in the tests. 14 new tests (7 shapes, 5 NaN-prefilled views, exactness and bit
  set, mutation control) pass in 0.09 s. The implementation review's nits 1 and 2 are fixed in
  `ee3a264d`. `4c62d410` restores the shape test. The views test now compares generator state and
  names its cases.
- **Reviewer band check (small, untimed).** From each worktree, I ran the harness's conditional fit
  at 10k, its clustered fit (1,003 clusters) and its point TMLE over three counterfactual means.
  For each I hashed `result.simultaneous` (critical value as `float.hex`, every band's limits,
  `draw_critical_values` and per-row `critical_values`). All three are identical between the arms
  (critical values `0x1.1fe16ce81c6e5p+1`, `0x1.1ff1574f0afcfp+1`, `0x1.305878e9de037p+1`; 10,000
  Mammen draws each). This confirms the behaviour M1 asks the evidence to record.
- **Branch state.** The branch now also carries `0630433e` (a `docs/roadmap.md` edit, committed
  00:29:56, after the packet; see m4). The prose ledger tests pass on the current tree
  (`pytest tests/unit -k prose`: 33 passed). `nox -s docs` was not run here.

## Findings

### Major

**M1. The public-cell digest does not compare the critical value or band limits bitwise, and the
packet says it does.** The comparison plan ("Semantics and witnesses") declares "at every public
cell the critical value, every band's lower and upper limits, and the A1 digest of every estimate"
as bitwise witnesses. `child.py:digest_result` hashes each estimate's `psi`, `variance` and
influence curve (which the multipliers cannot affect), `repr(est.inference)` (the string
`'influence_curve'`), `repr(est.support)` and `repr(result.summary())`. The summary is the printed
table: its "Simultaneous 95% bands" section rounds the limits to three decimals and never prints
the critical value. So at the `pub` (10k, 100k, 300k, 1m), `cluster` and `point` cells, the only
quantities the change can move are compared at display precision. Only the kernel cell (buffer
bytes) and the `curveband` cell (estimate, limits and critical value as bytes) compare bitwise.
The packet's Semantics line ("the full summary (including simultaneous intervals)", "every pair
bitwise identical") overstates this. The two caller shapes that design review finding 4 added,
the multi-estimand point band and the odd-width clustered band, are exactly the ones left
unwitnessed. The procedure's READY needs the required evidence to be complete.

My check above shows the bands are in fact bitwise, so this is an evidence gap, not a defect.
Fix:

1. In `child.py:digest_result`, also hash `result.simultaneous` when it is set:
   `float(critical_value).hex()`, each `bands[name]` as float64 bytes in sorted name order,
   `draw_critical_values` bytes and `critical_values` (as in the reviewer check), and emit the
   critical value's hex beside the digest.
2. Rerun the untimed bitwise cells (`point`, `cluster`, and one `pub 10000` pair) under a new label
   such as `bitwise-r2`, keeping the existing rows. Optionally add one `pub 100000` pair. No timing
   cell needs rerunning; the timing verdicts stand.
3. Correct the packet's Semantics line to say what each digest covers.

### Minor

**m1. The packet frames the kernel spread as if the cell were optional, and its "no overlap" claim
has no record.** The note "No verdict depends on the kernel cell alone" is misleading. Rev 2 makes
the kernel cell one of K6a's two acceptance cells, so a kernel miss would have made K6a REVISE
whatever the public cell showed. The cell passes, by 1.519 against 1.5. Separately, the acceptance
spread (sd of the log ratio 0.154) matches the overlapped first pilot's (0.149), not `pilot2`'s
(0.044). That is consistent with intermittent interference during the acceptance kernel run (the
spread sits in the candidate arm, and the candidate's two streaming passes may be more sensitive to
memory-bandwidth contention). It is equally consistent with the kernel measurement being noisier
than `pilot2` showed. Either way, the overlap explanation in rev 2.1 is not demonstrated. The
harness also records nothing that could support "no acceptance run overlapped other work": no load
average, process list or CPU steal. Fix: replace the sentence with "The kernel cell is a declared
acceptance cell and passes at the declared 7 pairs (lower 1.519 against 1.5); its acceptance spread
equals the overlapped pilot's, so `pilot2` understated the kernel noise." Restate the concurrency
note as the operator's statement and not a recorded fact, or support it. For later parts, have
`drive.py` record `os.getloadavg()` and a process snapshot before and after each run. For kernel
cells under about 30 ms, take the median of more fills per process (for example 25) so a 7-pair
cell resolves a 1.5 threshold with margin.

**m2. The profile's raw output is not in the evidence directory.** Design review finding 5 asked
for "the profile script, its command and its raw output" with an unprofiled time beside it,
before the pilot. Only `profile.py` is present. The 9.41 / 8.36 / 7.13 s figures, the 12-term
`BSpline` run (10.2 / 9.37 / 7.33 s) and the "under 0.6 s" basis total cannot be checked from the
directory. They also come from main `132849b6`, not the baseline `b2cc2573`, and `profile.py` times
`effect_curve()` inside the profiled block. Fix: add the two commands and their `pstats` output
(or rerun `profile.py 100000` and `profile.py 100000 spline` on `b2cc2573`, which is diagnostic
and not a timing comparison). Name the revision in the packet's Profile note, and say that the
total includes the effect-curve conversion.

**m3. The `pilot2` command is not in a script.** `pilot.sh` holds only the seed-51 kernel pilot,
so the seed-56 run is recoverable only from the plan text and the recorded orders (which I
matched). Fix: add `pilot2.sh` (or the line to `pilot.sh` with a comment) carrying
`drive.py kern 100000 5 pilot2 --seed 56`.

**m4. The branch carries a docs commit the packet does not mention, and the new roadmap text widens
the withdrawal's scope.** `0630433e` edits `docs/roadmap.md` after the packet was written, so
"later commits test-only" is no longer true. It also states "Reusing basis cross-products was
measured below any useful gain and dropped". Design review finding 5 and the comparison plan scope
that finding to the two profiled fixtures (linear and 12-term spline bases, 100k). Fix: update the
packet's revision line to name `0630433e` as docs-only, and change the roadmap clause to something
like "reusing basis cross-products measured below a useful gain at the profiled fixtures (linear
and 12-term spline bases, 100k) and was not changed". Run `nox -s docs` before handoff (CLAUDE.md).
The prose ledger tests already pass.

**m5. Environment record is short of the procedure's list, and the dependency source deviates
from plan 2.2 without a declaration in the plan.** `environment.json` has versions, CPU count and
thread variables. It lacks the CPU model and quota, available memory, and a concurrency record
(procedure, "Measure the public workflow"). It notes "session venv, not uv sync --locked", while
plan 2.2 says both arms use `uv sync --locked --extra all`. Both arms share one venv, so the
comparison is fair, but the deviation belongs in the comparison plan. Fix: add `lscpu` model,
cgroup CPU quota and `MemAvailable` to `environment.json`, and a one-line deviation note to the
plan's harness section.

### Nits

**n1.** The packet's mode line could say why `psi`, `variance` and the influence curve are in the
digest even though the change cannot reach them: they confirm the arms fit the same nuisances. That
makes M1's distinction explicit.

**n2.** "about 630 MiB at 1m in both arms": observed 604 to 631 (baseline) and 618 to 624
(candidate). Write "about 620 MiB (604 to 631)".

**n3.** The 10k RSS row reads "equal within 0.3 MiB"; plan 2.2 judges a ratio. Report the paired
c/b upper bound (1.005 over the 6 complete pairs) beside the range.

## Before-merge confirmations (procedure)

- Raw evidence reproducible: yes for every timing cell (scripts, seeds and orders verified); add
  the `pilot2` command (m3) and the profile output (m2).
- No failures silently removed: confirmed; 100 runs, all completed, all pairs complete.
- Thresholds stayed declared: yes. Rev 2.1 changed only the kernel pilot, before any acceptance
  run, kept both pilots, and could not move the verdict toward acceptance.
- Every exception has an owner: M1 and m1 to m5 belong to the implementing thread ("Implement plans
  PR 646 next"). Trigger: the `bitwise-r2` rerun and packet corrections. Checkpoint: before the K6
  PR opens. The plan 3.11 note and the post-merge 100k rerun on main are already owned in the
  packet.
- Isolated revert path: one branch of `_fill_multipliers`; reverting `dadd9ea7` alone restores the
  baseline bytes.
