# X318 study design review 2 (`snmm-clustered-thin`): the fixes of review 1

## Verdict: run after fixes

0 blockers, 1 should-fix, 5 nits. The declaration is ready as it stands at cleverly-tmle `e7b32838`: no law, size, seed, band or gate needs to change.
The should-fix is in the runner's checkpoint command only. S1 to S4, N1 and N2 are fixed.

Read: review 1 with its remediation table, `git diff e0643751..e7b32838`, `study/brief.md`, `study/ckpt.py`, and the driver code they call.
Neither repository was changed except for this file.

## Findings

### T1, should-fix: the checkpoint push can run out of its time limit, and always does in the 9-minute fallback

`tools/wait_run.py` kills a checkpoint command after `reserve - 60` seconds: 240 s with `--max-minutes 50`, 48 s with `--max-minutes 9`. The limit covers the pack, the
commit and the push. The brief packs every 45 minutes. With a call of 50 minutes the push falls at the start of the next call, so a pack holds about 50 minutes of fits, near
90,000 checkpoints at the observed rate of about 30 fits a second on 4 cores.

Evidence, with 90,000 checkpoint-like files (real pickles with jittered values, 273 MB uncompressed) and four busy processes:

| pack | preset 6 (now) | preset 1 | size, preset 6 / 1 |
| --- | --- | --- | --- |
| 90,000 checkpoints | 127 s (196 s in a run with less compressible values) | 35 s | 28.2 / 28.7 MB |
| 18,000 checkpoints | 26 s | 5 s | 5.6 / 5.7 MB |

- Fallback: `wait_run.py --max-minutes 9` with this pack was killed at 48 s and printed `ckpt-failed`. No pack was finished. The next try has more files, so no automatic push works.
- 50-minute calls: the pack fits, but it leaves only 45 to 115 s of the 240 s for the commit and the push.

The run itself is not harmed, and a pack made by hand works. The loss is the protection against a lost runner, as in S1.

Smallest fix: `preset=1` in `ckpt.py`, `--checkpoint-every 20` in the brief, and in the fallback sentence "use `--max-minutes 9 --checkpoint-every 10` with timeout `600000`". Does not
change the declaration.

### Nits

- **n1.** `study/` is not on `main` of the plans repo (it is on `claude/project-thread-hp3eyb`, `6a51f475`), and the setup builds `$CKPT` from `origin/main`. Merge it before launch. The setup's
  `ckpt.py exists` check would stop the runner otherwise.
- **n2.** "Resume" says to set up as above. On the same machine `$CKPT` exists, so `git worktree add` fails, although nothing is wrong. Say to skip that line when `$CKPT` exists.
- **n3.** The run key holds the full Python, numpy, scipy, pandas and scikit-learn versions. On a new machine with another Python patch release the restored checkpoints sit under another key and
  nothing is reused. The brief's log check shows it, but the brief does not say what to do. Add: "if it is not, stop the run, compare `_key.json` in the two folders and report".
- **n4.** A comment in the design test says that the mean SE over the SD is "above 0.95 elsewhere" than on `packed`. It is 0.937 and 0.941 on `sizes` and 0.948 on `spread0` (2,000 fits
  each). The pass probability does not move: at 0.92 the primary phase is the same to five digits.
- **n5.** The study docstring says that 39.99 clusters read the normal reference "just above the switch at 40". 39.99 is below 40. Say that the count rounds to 40.

n4 and n5 touch cleverly-tmle, so they would move the commit named in the brief. They can wait until after the run.

## Checks

### The fixes of review 1

| finding | fixed? | evidence |
| --- | --- | --- |
| S1 | yes | see "Pack during a run" below. T1 is a separate limit |
| S2 | yes | `dense40` has 160,000 fits. Its modifier gate passes with probability 0.99999 at 0.9392, 0.974 with the Monte Carlo error, and 0.935 at a true 0.9375. The docstring states the diagnosis |
| S3 | yes | the test computes the joint, and the docstring states it. Recomputed below |
| S4 | yes | 13 mutations (thin rows, SD, level, weight and noise flags, `THIN_MASS`, `LEAST_ROWS`, `LOG_WEIGHT_SD`, both counts, two seeds) each fail a pin test. The unchanged study passes |
| N1 | yes | `git add` has no `-f`, and no file the run writes there is ignored |
| N2 | yes | "Resume" fetches the branch and gives the whole `worktree add` line |

The 34 design tests pass. The other changes of the diff are a type annotation and the constant `SWITCH_KEPT`, so no fix broke anything.

### 1. Joint pass probability: no finding

Computed with separate code (`scipy.stats.beta` limits, the whole binomial support).

| `dense40` fits | joint | without the modifier gate | modifier gate alone |
| --- | --- | --- | --- |
| 160,000 (declared) | **0.997** | 0.997 | 0.99999 |
| 60,000 | 0.947 | 0.997 | **0.950** |

How `performance.py` applies the primary gates (all four targets of the six gated cells, 24 rows of 2,000 fits):

| gate | reads | limit |
| --- | --- | --- |
| bias | the 99% Student interval | inside 0.25 SD on both sides |
| coverage | the exact 99% interval, lower end only | at least 0.90, so 1,835 covered fits |
| SE ratio | the 99% bootstrap interval of the mean SE over the SD | inside [0.80, 1.20] on both sides |

No primary gate reads a point. The test applies the same three, so the remediation note is right that review 1 missed the interval on the SE ratio. In the property phase, coverage, the SE ratio and
the control's "below 0.95" read intervals. The control's "below the shipped coverage", the width and the withheld share read points. The joint leaves the last three out, and each passes with probability near 1.

- "At 60,000 the gate would pass with probability 0.95" holds (0.950).
- "Above 0.99" holds at the pooled values, and it rests on the primary SE ratio of `packed`. New fits on a root of this review (9,000) give 0.880, and pooled with both earlier
  pilots 0.885 (0.006). The joint is 0.997 at 0.89, 0.993 at 0.885 and 0.985 at 0.88. The product treats the two `packed` estimates as independent, so it is on the low side. The 0.90 rule is met in
  every case.
- The bootstrap spread that the test takes as 0.71 is 0.71 to 0.73 on `packed`, and at most 0.80 on the other cells tried.

### 2. Counts: no finding

The table, `CELLS`, the design test and `payloads()` all give 470,000. The primary phase is 6 x 2,000 = 12,000. The brief and `ckpt.py` say 482,000. The brief's 34 tests, 11 cells and
12 to 18 CPU-hours agree. The commit in the brief is the full hash of `e7b32838`, and it is the head of `claude/project-thread-hp3eyb` on the remote.

### 3. Pack during a run: no finding

The study's own property worker ran 1,320 smoke fits on three processes in a scratch HOME. Six of six packs made during the run worked, with three `.started` markers present each time. `restore` into
an empty HOME gave back all 1,142 packed checkpoints, with no marker and no lock. A run resumed there said "reusing 1142 checkpointed replicates", and its 13,560 rows equal those of the uninterrupted run exactly.

### 4. The brief: T1, n1, n2, n3

The rest can be followed as written. The guard's conditions (clean tree, pushed upstream, thread variables, empty output) are met by the setup. Both clones fetch every branch, so
`origin/claude/x318-clustered-thin-ckpt` resolves after the fetch. The declared run was not started here, so the whole path from launch to finish was read and not run.

## Remediation (row thread, 2026-12-23, cleverly-tmle `b19edeba`)

T1: `preset=1`, `--checkpoint-every 20`, and 10 with the 9-minute fallback. n1: this folder lands on plans main before the launch. n2 and n3: added to
"Resume". n4 and n5: corrected in the design test's comment and value and in the study's docstring. No law, size, seed, band or gate moved.
