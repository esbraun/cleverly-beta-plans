# Study design review 2: X132 Part B, pilot P0-B

Fix commit `c1d08964d1`, plan B rev B5 section 5, `brief-p0b.md` rev 1. Probes are in
`scratchpad/rev2/`.

## Verdict: fix first

All ten first-review findings are addressed. One fix brings in a new problem that moves a pilot
reading (finding 1). It needs a learner change and a 40-key smoke. Findings 2 and 3 are cheap
and belong in the same change.

## Status of the first review's findings

- **Gate fidelity (2, 3): resolved.** On 6 oracle keys, `cumulative_at(res, 11)` reproduced
  `nuisance_models()`'s cumulative p-values bit for bit, and `cumulative_at(res, 23)` reproduced
  `longitudinal_members(res, slopes=12)` bit for bit (B = 9200, same seed, same `work_rows`).
  The work cap does not bind at n = 2000, and seeds resolve from each key's own fit, as in a
  learned fit.
- **Gate probability: about 0.984 is right.** Gate (ii) at R = 57,500 passes when k is in
  [68, 155]: probability 0.9959 at a true rate of alpha' (the engine's redraw rate is
  20/9201 = 1.000 alpha'), and at least 0.999 at 0.8 to 0.95 alpha'. Gate (i) at R = 10,000
  passes with probability 1.000 at 0.05. The figure is sensitive to a liberal reference: 0.94 per
  gate at 1.1 alpha', and 0.94 for gate (i) at 0.065.
- **Flex learner (4), records (5), seeds (9): resolved.** `rng.random() < p` couples the
  rungs monotonically, so the shared `seed_label` gives true common random numbers. LB5's
  competing member moves to 5.3 with a stated reason.

## Findings

**1. Blocking. The LaggedProjection spline overfits node 2 and inflates the per-node findings
P0-B (b) reads.** At c = -2, n = 2000, 120 keys:

| node-2 learner | cumulative any | per-node treatment any | node-2 slope |
| --- | --- | --- | --- |
| spline x A1 (harness) | 0.86 | 13/120 = 0.11 | 0.82 |
| main terms `[W, L2, A1]` | 0.83 | 2/120 = 0.017 | 0.96 |

Node 2 accounts for 11 of the 13 per-node findings. The cause is the learner's variance on a
narrow logit spread (slope se 0.12). The law is not the cause: at c = 0 the spline gives
slope 0.97 and no cumulative findings. The smoke's 1/20 was a low draw. As committed, the LB4
per-node rate and decision (d)'s LB4 baseline would read the learner, and 5.3's claim
"per-node members read at size" would fail for a reason unrelated to the members. **Fix:** on
the width-4 design, use main terms `[W, L2, A1]`, optionally with `A1*L2`. Power is unchanged.
Update plan 5.1's learner text. Smoke 40 keys and require a node-2 slope near 1 and per-node
treatment findings at no more than about 0.03.

**2. Should-fix. LB4's top rung barely clears the power bar.** Power at c = -2 is 0.83 to 0.86.
With 300 keys, `chosen_lb4()` returns `None` with probability about 0.01 to 0.07, and decision
(d) then returns `None`. **Fix:** add c = -2.5 to `LB4_LADDER` (about 900 fits, under 1
CPU-h).

**3. Should-fix. The keepalive step cannot run as written.** Claude Code blocks a foreground
`sleep`. **Fix:** give the wait from `brief-slope-regen.md`,
`timeout 240 tail -f /dev/null || true`, between status lines.

**4. Note. Setup and restore races.** If runner A pushes between another runner's `git fetch`
and its `ls-remote`, that runner's checkout fails, and it then stops at "wrong commit". That is
safe but confusing. Fetch the branch inside the `if`. The restore block's `worktree add` fails
when `/tmp` survived a restart. Guard it with `[ -d $C ] ||`, and skip the untar when
`$O/chunks` exists.

**5. Note. Shard balance.** Shard 1 holds all 20,000 full LB0 and LB3 keys, about 24 CPU-h
against about 18 for each of B and C. That stays within the 1.5x trigger, but state it in the
table.

**6. Note. Summary labels.** `gate_oracle` also runs on `orc-LB3s` and `orc-LB6`. They cannot
reach 46,000 replicates, so they print `cumulative_pass: false` and `numbers_only: true`. Gate
only LB0 and LB3, or label the others as recorded. `learned_family_holds` is not acted on: add
it to `stop`. The `ORACLE_KEYS` comment says "four" gates. It is six.

**7. Note. Timing.** `seconds_nuisance_models` reads 0.0 because `learners()` caches the
reading, so `seconds_reading` includes the inverse-weight family. Say so in the reading.

**8. Note. LB5 is undetectable by the censoring member by construction.** A learner without
`A_t` is calibrated within its score groups on the pooled followers. Only the cumulative member
can see the effect, and with a coefficient of 0.5 on `A_t` that signal is weak. If both members
read about 0, 5.3's LB5 detection cell has nothing to size. Decide now: use a stronger `A_t`
coefficient, or make the claim through the cumulative member only.

**9. Note. Brief mechanics check out.** Chunk counts are 398, 398, 394, 220 and 690, 2,100 in
all. Branch names are distinct from Part A's. Resume skips finished chunks. Checkpoints go
through a second worktree with rebase-on-reject. The finish path follows Part A's `p0/`
convention. The budget (about 60 + 8 + 6 CPU-h) matches the smoke timings, which are per key
under 4 concurrent workers.
