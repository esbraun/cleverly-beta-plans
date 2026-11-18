# X106 part K5 acceptance review

Reviewer: Opus acceptance-review subagent, 2026-11-18. I worked independently of the implementer's context.
Reviewed: the [acceptance packet](acceptance.md), [comparison plan rev 2.2](comparison-plan.md),
[design review 1](design-review.md), [design review 2](design-review-2.md) and the
[implementation review](implementation-review.md) with its remediation table. The evidence is
`evidence/2026-11-18/`: results.jsonl (264 runs), child.py, drive.py, stats.py, pilot.sh,
accept.sh, bitwise.sh, their logs, probe1m.log and environment.json. The code is the baseline
worktree `/tmp/claude-0/k5/base` (`70ccd44`) and the candidate worktree `/tmp/claude-0/k5/cand`
(`1b8694a`, the same commit as the cleverly-tmle checkout HEAD). Both trees were clean when I
checked them. The binding rules are `rows/X106/plan.md` section 2 and
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. I ran no new timed cell. My
scripts are in `/tmp/claude-0/k5/accrev/`.

## Verdict

| component | verdict | basis |
| --- | --- | --- |
| K5a one family design per multi-size row set | **REVISE** (evidence only; no code change, no judged timing cell to rerun) | A1 1.211 [1.164, 1.260] against 1.10, A2 1.110 [1.067, 1.155] against 1.05, A3 1.214 [1.171, 1.259] against 1.10, N1 c/b upper 0.971 (time) and 0.978 (incremental RSS), N2 c/b upper 0.972, N5 c/b upper 0.938. Every pair whose two arms ran the same harness is bitwise. Gap: the N4 peak-RSS limit, declared in rev 2.1, has no counted pairs under the plan's rule, and the N3 RSS rule rev 2.2 added is unspecified (M1) |
| K5b debiasing inputs read once per nuisance fit | **REVISE** (same gap; it shares every timed cell with K5a, and N3 is its own cell) | as above |

Counts: 0 blocker, 1 major, 6 minor, 6 nit.

M1 closes with about 14 short runs (7 counted pairs each for `fixed` and `bspline` at 100k, roughly
4 minutes in all) and a packet edit. All 13 pairs on record (5 pilot, 3 descriptive, 1 count, per
cell) point the same way, so I expect both components to become READY with no code change. On the
question I was asked to judge, **the rev 2.2 redesign of N3 and N4 is a legitimate use of the
procedure's REVISE route, not threshold shopping**. The reasons are in "Rev 2.2" below. M1 and m5
are about how the redesign was finished, not about whether it was allowed.

## What was checked and confirmed

- **Every number in the Results tables.** I recomputed each one from `results.jsonl` with
  `recompute.py`: the geometric-mean paired ratio, the 95% t interval of the mean paired log ratio,
  and the arm summaries, over acceptance pairs only. I cross-checked several cells with
  `stats.py`. Every ratio, interval and RSS range matches to the printed precision:

  | cell | pairs | arm median s (packet) | arm mean s | recomputed ratio [95% CI] | sd log |
  | --- | ---: | --- | --- | --- | ---: |
  | A1 `default2` 100k `ep_own` | 7 | 3.786 / 3.129 | 3.770 / 3.115 | 1.211 [1.164, 1.260] | 0.043 |
  | A2 `default2` 100k `fit` | 7 | 6.450 / 5.858 | 6.475 / 5.835 | 1.110 [1.067, 1.155] | 0.043 |
  | A3 `default5` 100k `ep_own` | 8 | 7.476 / 6.107 | 7.456 / 6.144 | 1.214 [1.171, 1.259] | 0.043 |
  | N1 `default2` 10k `fit` | 24 | 0.762 / 0.689 | 0.768 / 0.715 | c/b 0.931, upper 0.971 | 0.100 |
  | N1 incremental `fit` RSS | 24 | | 13.9 / 12.3 MiB | c/b 0.897, upper 0.978 | 0.203 |
  | N2 peak RSS (A2's pairs) | 7 | | 331.2 to 333.3 / 317.3 to 324.5 MiB | c/b 0.963, upper 0.972 | 0.010 |
  | N5 `default2` 1m peak RSS | 7 | | 1,266.3 to 1,266.6 / 1,160.4 to 1,215.3 MiB | c/b 0.923, upper 0.938 | 0.017 |
  | N5 incremental RSS | 7 | | 919.5 to 919.9 / 812.1 to 866.7 MiB | c/b 0.892, upper 0.912 | |
  | N5 `fit` / `ep_own` | 7 | 77.19 / 70.45; 51.34 / 44.43 | 77.38 / 70.45; 51.58 / 44.40 | 1.098 [1.075, 1.122]; 1.162 [1.124, 1.201] | |

  The descriptive rows also match: 300k `fit` 1.091 [1.057, 1.126] and `ep_own` 1.142 [1.061,
  1.229], with RSS 547.0 to 549.1 against 513.4 to 513.8 MiB. `wide` gives 1.165 [1.090, 1.244] and
  1.226 [1.142, 1.317]. `logratio` gives 1.067 [1.025, 1.112] and 1.116 [1.031, 1.207]. 10 folds
  give 1.074 [1.046, 1.102] and 1.157 [1.129, 1.186]. Wide `Tensor` at 200k gives 1.008
  [0.889, 1.142] and 1.099 [0.927, 1.303]. `rule` gives 1.102 [1.062, 1.145]. `bspline` `fit` gives
  1.011 [0.822, 1.244] and `fixed` `fit` gives 0.969 [0.851, 1.104]. Design review 1's figures for
  the rev 1 wide-`Tensor` regression (0.39 to 1.26 s, 379 to 778 MiB) are quoted correctly, and the
  candidate is back at the baseline's time and memory there.
- **Pilots and pair counts.** The plan's pilot table matches: A1 1.213 (sd 0.021), A2 1.114 (0.020),
  A3 1.268 (0.054), N1 c/b 0.940 (0.118), N3 1.000 (0.056) and N4 c/b 0.984 (0.069). Under the plan
  2.2 formula, A1/A2 take 7 pairs (the larger of 7 and 7), A3 takes 8, and N1 takes 24 (time 24,
  incremental RSS 7, larger of the two). N5 takes 7 (peak-RSS pilot c/b 0.914, sd 0.006). N3 takes
  51. N4 takes **45**, not 44 (n2). N4 takes 33 with the 0.05 s floor, so it is REVISE either way.
  The acceptance runs used exactly these counts.
- **Pilot pairs excluded.** Every judged figure uses label `accept` only. Pilots are labelled
  `pilot` and N3/N4 timing is labelled `descr`.
- **Isolation and sentinels, every run.** All 264 runs have `isolation_ok` true. Every baseline
  run imported `/tmp/claude-0/k5/base/src`, recorded HEAD `70ccd44` and had sentinel
  `SieveDesigns` absent. Every pilot, acceptance, descriptive, count and bitwise candidate run
  imported `/tmp/claude-0/k5/cand/src` from HEAD `1b8694a`, with the sentinel present. The
  `probe1m` runs came from `d96349b` and the `smoke` runs from `32eb2db` (m3).
- **Order seeds.** For all 50 cells, the recorded arm orders equal those drawn from the declared
  seed (pilot 501 to 510, acceptance 511/513/515/520, descriptive 517, 519 and 521 to 526, count
  518, bitwise 531). Orders were not chosen by hand.
- **Completion.** The 264 runs form 132 complete pairs. 258 runs completed and 6 failed: the
  `missing` 10k, `rule` 10k and `rule` 100k bitwise pairs, both arms each, on the two harness bugs
  the packet names. All three were rerun as `bitwise-r` and completed. Every pilot, acceptance,
  descriptive and count run completed, with no timeout or guard.
- **Bitwise.** Base and candidate digests agree in 131 of 132 pairs, and each cell has one digest
  across all its pairs and labels. For example, `default2` 10k is `14a9…` in the bitwise, pilot and
  accept runs, and `default2` 100k is `792d…` in the bitwise, pilot and accept runs. The count
  cells' digests equal the descriptive cells', so the counting wrappers changed no result. The one
  mismatch is a harness artifact the packet does not report (m3).
- **Digest coverage against the plan.** `child.py` hashes, for EP cases, every quantity the plan
  lists: beta, debiasing coefficients, `score_before`/`score_after`, `targeted_t`/`targeted_r`,
  `cv_risks` as float bytes, `chosen`, `inner_seeds`, `inner_warnings`, `predict` on 2,000 rows,
  `clipped_share`, status, status reason and the fit warnings. For `rule` it hashes each estimate's
  psi and variance as bytes, the dataclass `repr` and the influence curve as bytes, plus every
  fold's `EPRuleRecord`, whose `cv_risks` is a tuple of floats and so is exact under `repr`. The
  standard error and interval derive from psi, variance and alpha. For `ep_cate` it hashes the
  `repr` of the dicts of floats that `fit_cv_replicate` and `fit_replicate` return, which is
  round-trip exact. That cell ignores the harness `n` and runs at 1k (the packet says so). `size0`
  was accepted in both arms (chosen 0), and `missing` has 9.6% of `Y` missing.
- **Limits fixed before runs.** The rev 2.1 limits in the plan's cells table equal the packet's.
  File times: design review 2 at 16:16:53, implementation review 16:23:11, `bitwise.log` 16:30,
  `pilot.sh` 16:31:55, plan (rev 2.2) 16:42:49, `pilot.log` 16:50:41, `accept.sh` 16:51:12,
  `results.jsonl` last write 17:26:26 and packet 17:27:22. In `results.jsonl`, every `accept` and
  `descr` row follows every `pilot` row. Rev 2.2 changed only N3 and N4.
- **Code and witnesses.** `git diff --stat 70ccd44 1b8694a` touches `ep.py`, `_rule_learners.py`,
  `test_ep_contract.py` and the new `test_ep_sieve_reuse.py`, as the packet states.
  `test_ep_sieve_reuse.py` runs 44 tests, all passing, on the candidate worktree. The five suites
  the implementation review named give 248 passed and 1 skipped (n5). `SieveDesigns.at` evaluates
  the family only when `nested_columns` returns positions, so a `BSpline` sieve evaluates each
  member itself. The harness count (48 against 48) confirms this.
- **Where the harness counts come from.** I traced each top-level `evaluate` in an untimed 10k
  `fixed+count` run in each arm with the harness's own wrapper. Both arms make 5 calls: `check` 1,
  `_curve_at` 1, `_result` → `raw` 1, and `predict` 2. The last two come from the harness digest,
  after the fit. So the plan's "2 for `fixed`" and "`M + 2FM + 1`" (45 for `bspline`) count inside
  `EPEstimator.fit`, while the harness's 5 and 48 add the same 3 calls in both arms (m2). Piece
  reads are 21 against 6, which is `FM + 1` against `F + 1` with F = 5 and M = 4, as the plan says.

## Rev 2.2: is the N3/N4 redesign legitimate?

Yes, as a decision. The way it was finished leaves one gap (M1) and one framing problem (m5).

- **The route is the one the rules prescribe.** Plan 2.2 (M10) says a cell sized above 30 pairs is
  REVISE, and the remedy is to "redesign the measurement or the claim, never an acceptance at 30
  pairs". The procedure adds: "If uncertainty cannot distinguish improvement from noise, the speed
  claim needs revision or remains unaccepted". It also points work claims to "deterministic
  work/allocation guards". N3 needed 51 pairs and N4 45, so both were REVISE by rule.
- **Timing.** The redesign came after the pilots and before any acceptance or descriptive pair (file
  times and row order above). The pilots are kept and disclosed. The rev 2.1 rows still stand in
  the cells table, so nothing earlier was discarded.
- **No threshold was moved toward a pass.** The 5% timing limit was neither loosened nor declared
  met. The timing claim was withdrawn to descriptive, and a narrower structural claim replaced it.
  Threshold shopping would mean choosing a limit that an observed result then clears. Here the
  pilot ratios (1.000, c/b 0.984) were not near any limit. No limit was re-set to sit under them.
  The other cells kept their rules, including N1's costly 24 pairs.
- **The substitute fits these cells.** N4 exists because of design review 1's finding 1, a
  fixed-size fit that evaluated the whole family. A count of evaluations tests that fault directly
  and deterministically, and the timing cell could only test it indirectly. The candidate's other
  extra work on these paths (a `FitState`, a `SieveDesigns` object, a type check and an equality
  per size, read-only views) is constant per size and does not grow with n.
- **What the redesign does not give.** The work count was known to pass when it was adopted,
  because the work guards already existed. It carries no information beyond the code reading, and
  it is not a timing nonregression. At fixed size and with B-spline sieves, a slowdown of up to
  about 20% is not excluded by the counted data: the descriptive c/b upper bounds are 1.217
  (`bspline`) and 1.175 (`fixed`) over 3 pairs. As information only, the pilot and descriptive
  pairs pooled (8 pairs, which the rules cannot count) give c/b 0.996, upper 1.049, and 1.002,
  upper 1.057. The packet has to say this plainly (m5). The fast-suite half of the new N3 claim
  also does not exist (m1).

## Findings

### Major

**M1. The N4 peak-RSS limit has no counted pairs, and the N3 RSS rule added in rev 2.2 has no
pairs or rule.** Rev 2.1 gave N4 two judged metrics: `fit` and whole-process peak RSS, each with
an upper bound at most 1.05 and floors of 0.05 s and 20 MiB. Only the timing metric was
unresolvable. The RSS metric has a pilot sd of 0.005 and sizes to n = 7 under the formula. Rev 2.2
replaced the cell with work counts "plus their peak RSS from the same pairs (pilot: …)". It names
no counted pairs, no rule and no n, and the parenthetical quotes pilot pairs, which count toward
nothing (R6). The packet's N3 and N4 rows give no RSS verdict at all. The descriptive table shows
the three `descr` pairs, which judge nothing.

On the data, the conclusion is not in doubt for `fixed`. The 3 descriptive pairs give c/b 1.007,
upper 1.016, an excess of 1.3 to 3.3 MiB per pair. The 5 pilot pairs and the count pair agree
(+0.6 to +3.8 MiB). But 3 is fewer than the formula's 7. For `bspline`, the 3 descriptive pairs
would not pass an upper-bound rule: c/b 1.030, upper 1.333, absolute excess upper bound about
81 MiB. The cause is one under-sampled baseline run (m4). In the other 7 pairs the candidate is
7 to 13 MiB lower. A rev 2.1 nonregression limit was therefore left without the evidence its own
rule requires, and the procedure's READY needs required evidence complete. This is an evidence
gap, not a defect.

Fix:

1. Before running, add a rev 2.3 note to the plan: "N3 and N4 peak RSS: upper 95% bound of c/b at
   most 1.05 with a 20 MiB floor, n = 7 from the pilots, new seeds, label `accept`". This keeps the
   rev 2.1 limit. The n comes from the formula and the pilot, not from the descriptive pairs.
2. Run `drive.py bspline 100000 7 accept --seed 527` and `drive.py fixed 100000 7 accept --seed
   528`, or any seeds not yet used, keeping every existing row. Add their `fit` times to the
   descriptive timing rows.
3. Add N3 and N4 RSS rows to the Results table with the recomputed upper bounds.

If the owner prefers to make no memory claim at fixed size or B-spline instead, the packet has to
say so. It must then record that the declared rev 2.1 N4 RSS limit was withdrawn after the pilots,
and why. I do not recommend this, because the limit is resolvable and cheap.

### Minor

**m1. No fast-suite witness backs N3's "no more basis evaluations" for a non-nested sieve, which
rev 2.2 says is "judged in the fast suite".** `test_a_single_size_never_evaluates_the_family`
covers `fixed`. `test_the_size_step_evaluates_the_basis_once_per_set_of_rows` covers the nested
default sieve. The `BSpline` tests check only `nested_columns` and outputs. I made a mutation on a
`git archive` copy that has `SieveDesigns.at` also evaluate the family for every non-nested member,
which is wasted work and returns the same designs. With it, `test_ep_sieve_reuse.py` and
`test_ep_contract.py` still pass (111 passed). Fix: add a work guard for
`Sieve(BSpline(["W1"], 4))` under CV inside `EPEstimator.fit` (expect `M + 2FM + 1` top-level
evaluations, none of them an extra family evaluation) and record that the mutation fails it.
Otherwise, change rev 2.2's sentence to "judged once in the harness".

**m2. The harness counts in the packet do not match the counts the plan states, and the packet
does not reconcile them.** The plan says both arms make 2 evaluations for `fixed` and
`M + 2FM + 1` (45) for `bspline`. The packet's table shows 5 and 48. My trace shows the extra 3
calls are the same in both arms: one `raw` evaluation in `_result`, and two `predict` evaluations
from the harness digest after the fit. The PASS (equal counts) stands. Fix: add one sentence to
the packet and plan naming the three calls. Otherwise, count only inside `EPEstimator.fit`, as the
unit guard does.

**m3. Some retries and harness changes are not reported, and "every pair bitwise" has one
undisclosed exception.** (a) In `probe1m` pair 2 (seed 3), the candidate digest is `65a5…` and the
baseline digest is `0eac…`, and `probe1m.log` prints `same_digest: false`. The baseline digest
equals every later 1m digest at `1b8694a`, and the candidate's equals the other probe pairs'. So
`child.py`'s digest changed between the candidate run and the baseline run of that pair (design
review 2 noted that the digest was being extended in parallel). It is not a semantic difference.
(b) Two `smoke` pairs at n = 2,000 (candidate `32eb2db`) are in `results.jsonl` and not in the
packet. (c) `child.py` was last written at 16:43:01, while the N5 pilot was running (`pilot.log`
16:50:41), to add `install_counts`. All N5 pilot digests are equal, so the edit changed no digest.
The script version that ran the earlier cells is not preserved, though. The procedure asks that all
retries and failures be reported. Fix: in "Deviations and retries", list the smoke pairs, the
probe digest mismatch with this explanation, and the mid-pilot harness edit. Narrow the Semantics
line to "every pair whose two arms ran the same harness". From now on, copy `child.py` per stage
(or record its SHA-256 in each run's identity line).

**m4. Two baseline runs were under-sampled by the RSS poller, and the packet reads one of them as
a real peak.** The median poll rate is 46 Hz. Two runs polled at 6.6 Hz. One is N1 accept pair 0's
baseline: 5 samples over 0.76 s, incremental RSS 5.4 MiB against about 14 MiB in every other
baseline run. The other is the `bspline` descriptive pair 1 baseline: 34 samples over 5.11 s
against about 230 normally, with a peak of 260 MiB against 308 to 314 MiB. The packet presents the
260 MiB as a lower peak. Both runs bias the comparison against the candidate, so N1's verdict
stands: without pair 0, the incremental-RSS c/b is 0.861, upper 0.873. Fix: correct the `bspline`
sentence to call that baseline run under-sampled. Report the sample counts. Have `drive.py` record
samples per second and flag runs below, say, 25 Hz, as K6's review asked for load records.

**m5. The packet presents N3 and N4 as PASS without saying that fixed-size and B-spline timing
nonregression stays unaccepted.** The Results rows read "N3 … PASS" and "N4 … PASS" under a table
whose other rows are nonregression limits. The scope line lists "B-spline, fixed size" without
qualification. A reader would take this as K5 accepted for timing on those configurations. Fix:
label the rows "work count (rev 2.2; replaces the timing limit)". In the scope or Expectations
section, say: "Timing nonregression at fixed size and with a B-spline sieve is not accepted. The
container's noise could not resolve 5% within 30 pairs. The counted data do not exclude about 20%
(descriptive c/b upper 1.22 and 1.18), and the claim there is no added basis work." Report the
pilot timing beside the descriptive timing, as rev 2.2 says.

**m6. The environment record is short of the procedure's list (K6 review m5, repeated).**
`environment.json` lacks the CPU model, the cgroup CPU quota, `MemAvailable` and any concurrency or
load record. It also does not state whether both arms used `uv sync --locked --extra all`, as plan
2.2 requires, or the shared session venv. Both arms used one interpreter, so the comparison is
fair. Fix: add `lscpu` model, the quota, `MemAvailable` and the dependency source, plus a one-line
deviation note in the plan if the venv is not the locked sync.

### Nits

**n1.** The arm columns of the Results table are medians, but the header does not say so (means:
A1 3.770 / 3.115 s, N1 0.768 / 0.715 s). Label them, or use means as K6 did.

**n2.** N4's pilot needs 45 pairs (`stats.py fixed 100000 pilot fit 0.9523809523809523`), not 44.
It needs 33 with the floor. The N5 pilot result (c/b 0.914, sd 0.006, n = 7) and N1's
incremental-RSS pilot n (7) appear nowhere. Add them to the rev 2.2 pilot table.

**n3.** The plan's header still says "Rev 2.1". Rev 2.2 says "after the pilots", but it was saved
while the N5 pilot was still running. That is harmless, because N5 is untouched and its n comes
from its own pilot. Update the header and the wording.

**n4.** N2 is reported as per-pair ranges. The rule judges the upper bound, so add "c/b 0.963,
upper 0.972".

**n5.** "Targeted suites 320 passed, 1 skipped" names no command. The five suites the
implementation review listed give 248 passed and 1 skipped on `1b8694a`. `test_ep*.py` with
`test_learned_rule_ep*.py` gives 359 passed and 1 skipped. Name the command. Before the PR, run
the fast suite (`pytest -q -n auto --dist loadgroup`) and `nox -s docs`, as CLAUDE.md requires.

**n6.** Plan 2.2's default order is alternating (ABAB). The harness draws a seeded per-pair order.
The procedure allows this ("randomized or alternating"), and I verified that the orders are
reproducible, but the K5 plan should state it. Rev 2.2 was not independently reviewed before the
acceptance runs, and this review is its first independent check. The procedure requires review
before acceptance runs for the plan, and its text does not settle whether that covers a later
revision. Later parts could send such a revision to a short review before the first counted pair.

## Before-merge confirmations (procedure)

- **Raw evidence reproducible:** yes for every timed cell. The scripts, seeds and orders are
  verified, and every judged figure recomputes. The counting wrapper is in `child.py`. The
  version of `child.py` that ran the early cells is not preserved (m3).
- **No failures silently removed:** the 6 failed bitwise runs are disclosed and rerun. The smoke
  pairs and the probe digest mismatch are not disclosed (m3), but neither is a removed failure of
  the change.
- **Thresholds stayed declared:** yes. Rev 2.1's limits are unchanged in every judged cell. Rev 2.2
  withdrew the N3 and N4 timing claims to descriptive before any counted pair and moved no limit
  toward a pass. It left the N4 RSS limit without counted pairs (M1).
- **Every exception has an owner:** M1 and m1 to m6 go to the implementing thread ("Reuse EP sieve
  predictions"). The trigger is the M1 RSS pairs, the m1 work guard and the packet corrections. The
  checkpoint is before the K5 PR opens. The post-merge A1/A2 rerun on main is already owned in the
  packet.
- **Isolated revert path:** the two private helpers and their call sites. Reverting the K5 commits
  (`32eb2db..1b8694a`) restores the baseline.
