# X106 part J3 acceptance review

Stage: **implementation acceptance, after paired performance runs** (procedure "Acceptance packet
and reviewer verdict"). Reviewed: `rows/X106/J3/acceptance.md` against `comparison-plan.md` rev 3,
`design-review.md`, `implementation-review.md` (with its remediation table), `rows/X106/plan.md`
section 2 (2.2 count rule and nonregression floors), the procedure, and part F's "Small-data
nonregression" precedent. Raw evidence: `evidence/2026-11-18/` (`pilot.jsonl`, `accept.jsonl`,
`trace.jsonl`, `descr.jsonl`, `drive.py`, `child.py`, `stats.py`, `sentinels-all.json`,
`pickles.sha256`, `environment.json`, the three lane scripts). Code: baseline `70ccd44`
(`/tmp/claude-0/wt3/base`), J3a `51635a3`, J3b `e737bd8`, J3d `811fa17`. Reviewer: independent
Opus subagent, 2026-11-18. I edited no worktree and no evidence file. Every gate was recomputed
with my own script, not `stats.py`
(`/tmp/claude-0/-home-user/9fc1455f-d8ce-5a01-b3d4-3b0a149b8425/scratchpad/recompute.py`).

## Verdicts

| subpart | verdict | gating findings | basis |
| --- | --- | --- | --- |
| J3a `SurvivalDRTMLE` (E, bitwise) | **ACCEPT** | none (minors 1, 2, 3, 5, 6 are packet and evidence edits; no rerun) | every gate reproduces; 59 counted pairs plus trace and descriptive runs all bitwise and isolated |
| J3b `weights` plot (D, E helper) | **ACCEPT** | none (minors 1 to 5; nit 9) | every gate reproduces; the 10k cell passes on the floor and also on a bound reading of it (0.042 s < 0.05 s) |
| J3c regimen MSM | **AGREE** with "assessed, below practical threshold" | none | stacked copy at most 13 to 18% of peak at p = 2 and 6; reopen trigger stated |
| J3d learned rules (E, bitwise) | **ACCEPT** | none (minors 1, 2, 3, 5) | every gate reproduces; 1m RSS gain 1.318x (lower 1.309) with time 0.996 (upper 1.022) |

Counts: **major 0, minor 6, nit 5.** No finding changes a number or a verdict. The minors ask
for packet and evidence edits, not new runs.

## Findings

### 1. Minor (all). The harness files in the evidence are not the exact versions that produced every record, and one lane's command is missing

Locator: `evidence/2026-11-18/child.py`, `drive.py`; the working copies in `/tmp/claude-0/j3/h/`
and `/tmp/claude-0/j3/runs/`. File times (wall-clock mapped from each record's
`perf_counter`):

- `child.py` was last written at 17:08, after every `pilot`-label run (16:46 to 17:06) and before
  the `pilot-r5` runs (17:08:55). So the single-call pilots ran an earlier `child.py` (presumably
  without `--repeats`). It is not kept and no diff is given.
- `drive.py` was last written at 17:44, after every counted run (acceptance ended 17:50 only for
  J3a 300k, whose last pair started before 17:44 and whose driver process had loaded the old file).
  The packet discloses this one ("`drive.py` in the evidence carries the fix").
- The J3b 10k (seed 84, 7 pairs) and J3d 10k (seed 86, 24 pairs) acceptance cells ran in a third
  lane (17:10:22 to 17:14:10, log `/tmp/claude-0/j3/runs/accept-lane3.log`) whose command is in
  no script in the evidence. `accept.sh` covers the other acceptance cells only.
- Records carry neither `repeats` nor the pinned core. I confirmed `--repeats 5` from the stage
  sample counts instead: the 10k stage holds a median of 7 (J3b) and 20 (J3d) polled samples in
  the single-call pilots against 33 to 35 and 84 to 88 in `pilot-r5` and acceptance. Seeds are
  confirmed by regenerating every cell's arm orders from its seed (all 23 seeded cells match).

Nothing here moves a result: the stage structure of every record matches the evidence harness,
and the polling change affects only the polled peak, which I checked against `ru_maxrss` (finding
list in "What I recomputed"). Remediation: add the third lane's command (and the three lane logs)
to the evidence; state in the packet that pilots ran the pre-`--repeats` `child.py` and counted runs
the pre-fix `drive.py`, with a one-line description or diff of each change; in future, write
`repeats` and `cpu` into each record.

### 2. Minor (J3b, J3d; process). The 10k median-of-5 reading and the J3b 7-pair floor shortcut were written down after their acceptance pairs ran

Locator: `comparison-plan.md` "Pilots and counts (rev 3)" (file written 17:15:02); packet
paragraph under the gates table. Timeline from the records: `pilot-r5` J3b 17:08:55 to 17:09:26,
J3d 17:09:30 to 17:10:04; acceptance J3b 10k 17:10:22 to 17:11:07, J3d 10k 17:11:10 to 17:14:10;
rev 3 saved at 17:15:02. Plan 2.2 lets a part loosen a default only "saying why before runs", and
the median-of-five statistic is a change of measurement that lowers the pair count. The packet
says this plainly ("committed after those pairs ran"), so the disclosure is honest. I accept it
because (a) the reading is part F's R1 verbatim, accepted there by review, with rules and limits
unchanged; (b) the `pilot-r5` runs were scripted in `accept.sh` (17:08) before any acceptance
data existed, which fixes the reading before acceptance; (c) the counts are mechanical (I get 24
and 35 from the `pilot-r5` pairs with the 2.2 formula); (d) the single-call pilots were already
centred near zero (cand/base 0.982 and 0.985). The other cells' counts (15, 7, 7, 7, 7, 12) were
fixed in `accept.sh` before their runs and equal the formula's output.

The J3b 10k cell combines both of part F's harness readings: the pilot-floor shortcut sets the
count (F's m1) and the point-mean floor decides the verdict (F's m2). Part F never needed both in
one cell. With 7 pairs the upper 95% bound of the mean paired difference is 0.042 s, so the cell
passes even if the floor is read as a bound; the packet should say so, since it removes the
ambiguity F's m2 named. Remediation: in the packet, add the timeline above (or "rev 3 written at
17:15, after the 10k acceptance pairs at 17:10 to 17:14") and the J3b 10k difference bound
(+13 ms, upper 0.042 s).

### 3. Minor (all; harness). Three cells ran at once, against the plan's "at most two"

Locator: plan "Order and slots" ("At most two cells run at once, each pinned to its own core");
packet "Machine" line ("at most three cells at once on cores 1 to 3"). From 17:10 to 17:50 lane 1
(J3a 300k), lane 2 and the third lane (then `lane3.sh`, on core 3) overlapped, including J3b
descriptive children at 9.2 to 9.8 GiB RSS beside the J3a 300k pairs on a 15 GiB machine. The
packet states three cells but does not call it a deviation. Each child was pinned to its own core,
both arms of a pair never overlapped, and the paired ratios show no disturbance (J3a 300k
acceptance sd of log ratios 0.024 against the pilot's 0.037). Remediation: name it as a
deviation in the packet with that reason.

### 4. Minor (J3b). The pickle hash is recorded, not checked, by each run; two pickles have no recorded writer

Locator: plan J3b acceptance cells (R1-8: "its sha256 is recorded in the evidence and checked by
every run"); `child.py` emits `input` with the sha256 and `drive.py` stores it as
`result.input_sha256`, but neither compares it. I compared post hoc: all 52 `weights` records (pilot,
`pilot-r5`, acceptance, trace, descriptive) match `pickles.sha256` for their file, and the
current `w10k-T2.pkl` still hashes to `65061794...`. The 1m and 300k T = 12 pickles were written by
the baseline worktree (`lane3.sh`, `prof.py` with `SAVE_RESULT`). The two counted pickles
(`w300k-T6.pkl` 15:54, `w10k-T2.pkl` 16:18, both before the pilots) have no writer command in the
evidence; the 10k one holds the two regimens the plan names (I loaded it). Since both arms read the
same bytes and J3b changes no fitting code, this cannot bias a comparison. Remediation: say in the
packet that the hash check was a post-hoc comparison (as the brief's "recorded per run" says), and
add the writer command of the two counted pickles.

### 5. Minor (all). The packet leaves out template fields

Locator: packet header block against the procedure template. Missing or only implied: **Scope**
(n ladder per subpart, and exclusions: J3a static arms of a binary baseline treatment with hazard
nuisances, `n_folds = 3`, T = 6 and 10 only; J3b three regimens on LTMLE fits loaded from pickles,
warm calls; J3d `make_longitudinal(censoring=False)`, V = 3 and 10), **Library/native decision**
(NumPy only, in the plan), **Verdict per component**, and **Rollback / follow-up owner, trigger and
next checkpoint** (one PR per subpart reverts alone; the `hazard_clever` hand-off to J2 has no
named trigger; the "after merge" 100k rerun on main from plan 2.5). Remediation: add those lines;
the procedure's last sentence ("acceptance applies only to the listed configurations") needs the
scope line to mean anything.

### 6. Minor (J3a). The plan's memory-guard bounds no longer match the test

Locator: plan J3a "Witnesses", memory guard (b): "at most `10τ` arrays ... baseline's net peak
more than 2x"; `tests/unit/test_drift_retention.py:304-305` in `51635a3`: `16 * tau * array` and
`> 1.5 *`. Implementation review finding 4 suggested relaxing the traced bound, and the
remediation table records the new values, so the change is reviewed. Rev 3 of the plan still states
the old bounds. The new bound still fails the baseline (its net peak was 172.7 arrays at τ = 8,
above 128). Remediation: update the plan's guard bullet (or note it in the packet's Semantics), so
the plan describes the test that ships.

### 7. Nit (all). Trace runs drew an arm order

Plan: "Deterministic `tracemalloc` runs draw no arm order (one run per arm, baseline first)".
`lane3.sh` passed seeds 91 to 93, and J3b and J3d ran the candidate first. The statistic is
deterministic, so order does not matter; seeds 91 to 94 (94 for the J3a 1m descriptive pair) are
also not in the plan's seed list. State them in the packet.

### 8. Nit (packet text). Small number wording

"211 MiB against 9.8 GiB and 905 MiB": the J3d run's polled peak is 212 MiB. "J3b's cold first
call fell from about 1.0 s to 0.3 s at 1m": base 1.03 to 1.18 s (mean 1.11), candidate 0.29 to
0.32 s. Neither changes a conclusion.

### 9. Nit (Claim). Qualify J3b's headline

"J3b makes the weights plot 2.6x faster at 300k" is the warm construction call on a loaded fit with
three regimens (the cold call is descriptive, 0.38 to 0.21 s in the 300k acceptance pairs).
Write "2.6x faster on a warm call at 300k, T = 6, three regimens". Likewise J3d's "no time change"
means a ratio of 0.996 with upper bound 1.022.

### 10. Nit (plan text). Sentinel file name

The plan names `sentinels.json`; the evidence holds `sentinels-all.json`. The content matches
the heads and sentinel definitions the plan gives.

### 11. Nit (J3a sentinel coverage). HEAD plus sentinel does not see an uncommitted edit

The J3a sentinel hashes `fit_coefficients` and `_bin` only; `_loo_error`, `smooth` and
`target_drift` also change. The HEAD check covers commits but not a dirty worktree during the runs.
All four worktrees are clean now (`git status --short` empty), so I see no sign of one. A future
harness could record `git status --porcelain` per run.

## Claims and descriptive cells

- **Claim** is supported. J3a: base/cand 1.123 means the candidate takes 0.89 of the baseline time,
  so "cuts by 11%" is right; the 1.43x is one deterministic traced run per arm, as labelled. J3b:
  see nit 9. J3d: 1.318x polled (lower 1.309), 1.337x `ru_maxrss`. "Handed to J2" matches the plan's
  "Assessed and not taken". "J3c stays assessed below threshold" matches the design review's
  agreement.
- **Descriptive cells** reproduce (table below). The growth claim for J3b (2.62 at 300k T = 6, 4.34
  at 1m T = 6, 4.56 at 300k T = 12) is supported in direction; it rests on 3 pairs per cell and is
  labelled descriptive. The "3 of 13 regimens" for T = 12 is right (`prof.py` builds `T + 1`
  switch regimens). The two low polled peaks are as described, and no counted run is affected
  (largest polled/`ru_maxrss` gap among counted runs is 2.0%; the packet's "within 10%" is
  conservative).
- **Semantics**: the bitwise claim on every run is confirmed by digest equality in all 152 pairs
  (counted and not). The digests cover estimates, variances and influence curves, every drift
  record (J3a), plot PNG, SVG and `notes` bytes (J3b), and the learned record with dtype and the
  stitched assignment (J3d). The witness statements match the implementation review's remediation
  table.

## Code spot check

- Heads: base `70ccd44`, J3a `51635a3`, J3b `e737bd8`, J3d `811fa17`, equal to
  `sentinels-all.json`; each candidate is three or four commits on `70ccd44`, worktrees clean.
  Diffs touch only the declared files (J3a `drift.py`, `_kernel.py`; J3b `longitudinal/weights.py`,
  `plotting/_weights.py`; J3d `learned.py`, `estimator.py`) plus tests.
- J3a `_kernel.py`: `bincount` over `concatenate([left, left + 1])` accumulates each bin in the
  order of the two `np.add.at` calls; `take` on the one-dimensional rows reads the same elements;
  the all-finite exit returns `mean(residual**2)`, the masked form's value there. Bitwise as
  claimed.
- J3d: codes cast to int8 at the fold return; the record casts with `copy=False` and computes
  shares and disagreement on 0/1 values, which `np.mean` sums exactly in float64 whatever the
  chunking (integer counts below 2^53). `first_arm == assignments[fold, :, 0]` compares float to
  int8 exactly. The record is built before the recursion, which then holds `codes_only()`.

## What I recomputed

Integrity, all 304 records (152 pairs): reason `completed`, return code 0, imported path under the
arm's worktree, HEAD equal to the arm's head in `sentinels-all.json`, all three sentinels equal to
the arm's, the component's sentinel different between arms, NumPy 2.5.4, `isolation_ok` true; no
retries or missing arms; pair indices contiguous; digest equal in every pair. Pair counts: J3a
300k 15, 100k 7, 10k 12; J3b 300k 7, 10k 7; J3d 1m 7, 100k 7, 10k 24, equal to rev 3. Arm orders
regenerate from the planned seeds (70, 71, 72, 73, 74, 75, 76, 77, 80, 81, 82, 83, 84, 85, 86, 97,
87 to 90) in every cell. No stage under 3 samples in any counted run.

Pilot counts with the 2.2 rule (my script):

| cell | ratio | sd log | n |
| --- | ---: | ---: | ---: |
| J3a 300k time (b/c, 1.05) | 1.1197 | 0.0368 | 15 |
| J3a 100k time (c/b, 1.00) | 0.8858 | 0.0298 | 7 |
| J3a 10k time (c/b, 1.10) | 0.9113 | 0.0937 | 12 |
| J3b 300k construct (b/c, 1.4) | 2.7482 | 0.0920 | 7 |
| J3b 10k single call (c/b, 1.10) | 0.9823 | 0.2125 | 134 |
| J3b 10k median of 5 (c/b, 1.10) | 0.9344 | 0.1509 | 35 (all differences under 0.028 s) |
| J3d 1m peak RSS (b/c, 1.2) | 1.3236 | 0.0004 | 7 |
| J3d 1m time (c/b, 1.15) | 0.9726 | 0.0209 | 7 |
| J3d 100k time (c/b, 1.15) | 0.9815 | 0.0340 | 7 |
| J3d 10k single call (c/b, 1.10) | 0.9848 | 0.1811 | 103 |
| J3d 10k median of 5 (c/b, 1.10) | 0.8982 | 0.1537 | 24 |

Acceptance gates (geometric mean of paired ratios; 95% t bounds on the mean log ratio):

| cell | k | ratio | bound | packet | gate |
| --- | ---: | ---: | ---: | --- | --- |
| J3a 300k time b/c | 15 | 1.1229 | lower 1.1083 | 1.123 / 1.108 | pass (>= 1.05) |
| J3a 300k polled peak c/b | 15 | 0.9255 | upper 0.9338 | 0.926 / 0.934 | pass (<= 1.02) |
| J3a 300k `ru_maxrss` c/b | 15 | 0.9255 | upper 0.9338 | "equal" | |
| J3a 100k time c/b | 7 | 0.8678 | upper 0.9164 | 0.868 / 0.916 | pass (<= 1.00) |
| J3a 10k time c/b | 12 | 0.8923 | upper 0.9219 | 0.892 / 0.922 | pass (<= 1.10) |
| J3a 10k incremental RSS c/b | 12 | 0.9167 | upper 0.9316 | 0.917 / 0.932 | pass (<= 1.05) |
| J3b 300k construct b/c | 7 | 2.6201 | lower 2.3890 | 2.620 / 2.389 | pass (>= 1.4) |
| J3b 10k construct c/b | 7 | 1.0868 | upper 1.3085 | 1.087 / 1.309 | ratio fails 1.10; mean diff +0.0132 s (upper 0.0421 s), pass on the floor |
| J3b 10k incremental RSS c/b | 7 | 0.9887 | upper 0.9895 | 0.989 / 0.990 | pass (<= 1.05) |
| J3d 1m polled peak b/c | 7 | 1.3178 | lower 1.3089 | 1.318 / 1.309 | pass (>= 1.2) |
| J3d 1m `ru_maxrss` b/c | 7 | 1.3370 | lower 1.3281 | 1.337 / 1.328 | reported |
| J3d 1m time c/b | 7 | 0.9964 | upper 1.0224 | 0.996 / 1.022 | pass (<= 1.15) |
| J3d 100k time c/b | 7 | 0.9790 | upper 1.0467 | 0.979 / 1.047 | pass (<= 1.15) |
| J3d 10k time c/b | 24 | 0.9706 | upper 1.0158 | 0.971 / 1.016 | pass (<= 1.10) |
| J3d 10k incremental RSS c/b | 24 | 0.8552 | upper 0.8620 | 0.855 / 0.862 | pass (<= 1.05) |

The 10k incremental RSS cells of J3b and J3d are measured over the five-call stage; the single-call
pilots give 1.0 to 0.6 MiB (J3b) and about 16 to 13 MiB (J3d), both well inside the 20 MiB floor, so
the change of reading does not hide a memory regression.

Traced (one run per arm, MiB): J3a last-horizon `target_drift` 215.9 to 151.1 (1.43x, gate 1.3x);
J3b call 134.2 to 11.2 (12.0x, gate 5x); J3d whole fit 1,174.8 to 753.8 (1.56x, gate 1.25x). All
equal to the packet.

Descriptive (per pair, base / cand): J3a 100k T = 10 79.5/74.1, 79.4/71.2, 81.8/70.3 s, `ru_maxrss`
about 1,220 / 1,108 MiB; J3a 1m T = 6 318.2/298.7 s, 4,965/4,407 MiB; J3b 1m 2.93/0.61, 2.96/0.66,
3.07/0.80 s, cold 1.03 to 1.18 / 0.29 to 0.32 s; J3b 300k T = 12 2.27/0.49, 2.16/0.64, 2.45/0.40 s;
J3d 1m V = 3 12.26/11.14, 11.71/10.69, 11.75/11.45 s, 905/811 MiB. Means and ratios match the
packet's table. Low polled peaks: J3b 300k T = 12 pair 1 candidate 211 MiB (`ru_maxrss` 9,828) and
J3d 1m V = 3 pair 2 baseline 212 MiB (`ru_maxrss` 905); no other run off by more than 10%.
