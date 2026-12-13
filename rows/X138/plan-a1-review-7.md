# X138 plan A1, review 7 (Opus study-design reviewer, 2026-12-11)

Reviewed: `plan-a1-rev6.md` rev 6.1 (commit 1f6dd4a), limited as review 6 asked to 3.1 (burn-in,
windows, restart), the sealed table in 3.3, section 3.4, the witness table in 5.4 and the
"Response to review 6" table. The section 2 text that those parts depend on (the v0 and kappa
rules, the ceiling, the moment start, the rule S cells) was read too. Scratch:
- I reran the author's `/tmp/x138r61/witness.py`, `h.py`, `prev.py`, `thr.py`, `thr2.py`,
  `hull.py` and `budget.py` on the p02b records.
- `/tmp/rv7_b2.py` is `budget.py` with the heavy cells labelled.
- `/tmp/rv7_hull2.py` and `/tmp/rv7_hull3.py` test trims against the hull LP.

All of these only read records.

**Verdict: ready after minor fixes.**
- Every review 6 finding is resolved in the text.
- The four declared deviations are sound.
- The spot-checked margins, the hull list and the 16.3 h budget reproduce exactly.
- Nothing is widened.
- Five minor findings remain. Each one is a choice that a mechanical runner would otherwise make,
  and each has exact replacement text below, so none needs another review.

## 1. Review 6 findings in the text

| finding | resolved | note |
| --- | --- | --- |
| R6-M1 | yes | Stability-ended burn-in (at least 60 min, 20-min halves within 1.05x, 3 h cap), reference from the last 40 min, the same rule on restart. The 2.5 sd argument checks: at about 41 s a set, 20 minutes holds 25-29 readings, and the median-of-medians log-sd is about 0.013, so the difference has a log-sd of about 0.02. Residual: a burn-in can still end on a *stable* slow phase that later steps faster. The rule cannot see that, and the windows and the 25% stop then end the attempt. Name it in Risks (R7-m2 text). |
| R6-M2 | yes | Every sealed-file cell is measured three times, whatever its cost. The rotation is gone. One sealed-file cell is booked as heavy grid (R7-m3). |
| R6-M3 | yes | 18,000 x 60 mid-only and 560 x 355 added, with numeric margins. Reproduced below. |
| R6-M4.1-4.10 | yes | The 24 and 10 boundary tuples check: pi = v p / (0.8 n) and round(kappa p / 0.8) match every entry, including Python's round-half-even at 397.5 and 887.5. The boundary rule, requeue, crash, 25% evaluation, moment start, files, seeds and mid levels are all stated. Gaps that remain: which worker runs a set (R7-m1), and which lasso regression cells each candidate is fitted on (R7-m5). |
| R6-m1 | yes | Stop above 18 h after the trim. Item 3 is dropped, item 2 is the coded cell only. The 1.8 h recheck reproduces (554 + 1,605 + 4,261 s). The trim can be partly spent before it is needed (R7-m2). |
| R6-m2 | yes | "Cannot fail here" is defined before unsealing and "uninformative" after. Both withdraw the claim. The arithmetic is stated. |
| R6-m3 | yes | Cell medians are used in the v0 and kappa rules. |
| R6-m4 | yes | The c_max and u_max estimators are no longer circular. |
| R6-m5 | yes | The hull list reproduces exactly (`hull.py`). Pooled coordinates are stated, and the restore clause is removed. |

The "Response to review 6" table matches the text. One count in its R6-M2 row (10 cells) is off
by the thread check of R7-m3.

## 2. The declared deviations

- **Restart settles for 40 min minimum with a 1 h cap, then compares with the original
  reference: sound.**
  - Settling only has to establish stationarity, and two 20-minute halves are the minimum for the
    end rule.
  - The protection is the comparison with the unchanged reference, by the same set rule as every
    window.
  - It is missing a bound on downtime (R7-m4).
- **Crash windows not counted toward the 25% stop, with a third restart stopping the run:
  sound.**
  - A crash window has no closing set, so it carries no evidence about machine state. Its fits
    are requeued anyway.
  - The restart limit bounds the cost.
- **Sentinels in their own file: sound,** and better than the tagging I suggested. No fit can
  read them by accident.
- **Heavy grid cells measured once: sound** (unchanged from review 6).
  - Three measurements would add 6.4 h, which reproduces as 2 x 3.21 h.
  - The pooled multi-parameter fit absorbs isolated bursts.

## 3. Spot checks

**Witness margins** (reran `witness.py`, `h.py`, `prev.py`, `thr.py` and `thr2.py`):

| witness | plan | rerun |
| --- | --- | --- |
| (a) H3, 3,500 x 60 | 0.26 / 0.27 | 0.261 / 0.270 |
| (b) boosting / forest | 5.16 / 5.22; 3.43 / 3.84 | 5.16 / 5.22; 3.43 / 3.84 (beta 0.56 / 0.97) |
| (e) forest as coded, 18,000 x 60 | 0.36 / 0.40 | 0.36 / 0.40 |
| (e) boosting as dense | 7.09 / 7.65; 4.56 / 4.97; 2.01 / 2.07 | identical |
| (h) LR2, 560 x 355 and 500 x 250 | 0.29; 0.57 | 0.29; 0.57 (stable over 3 seed sets) |
| (c) thresholds | h ≥ 0.348 / 0.377 | ln 2.25 / ln(1/(4 pi (1 - pi))) gives 0.348 at pi = 0.025 and 0.377 at pi = 0.03 |
| (f), (g) | 0.14-0.20; 0.03-0.13 | s1/s4 at 1k x 12 is 0.14-0.20; lasso regression 700 x 24 has s1 about 0.04 and o4 0.26-1.16 |

- **One observation on (h).** The sealed 560 x 355 sits next to the grid cell 555 x 355 (kappa
  1.25). As an extension gate it tests the column mix (0/71/0/284 against `mixed`) more than
  interpolation in kappa. It still clears the r bar, and 500 x 250 remains the interpolating gate.
  No change is needed.

**Budget** (reran `budget.py`):
- light: 968 fits and 2.32 h per pass, so 6.96 h for three passes;
- heavy grid: 43 fits, 3.21 h;
- heavy sealed: 10 cells, 30 fits, 2.91 h;
- triples: 0.25 + 0.08 h per pass.

With 1.0 h burn-in, 0.45 h sentinels, 0.4 h overhead and 0.3 h requeue, the total is 16.26 h,
which matches the plan's 16.3.

**Hull**: the output reproduces the 3.3 list exactly.

## 4. The long-burn-in risk: recommended rule

**What actually bites.**
- The plan is 15.3 h after the burn-in at p02b speeds, and the trim saves 0.22 h. So the 18 h stop
  fires only when either:
  - the burn-in exceeds about 2.92 h at p02b speed; or
  - block 1 runs about 1.125x slower than p02b after a 1 h burn-in.
- **The trim can be spent before it is needed.** The three trim cells go into the heavy triple
  draw, so each has a 1/3 chance of landing in block 1. A cell in block 1 has run before the
  projection, so the trim's expected saving is about 0.15 h, not 0.22 h.

**A second trim tier is not sound.** I tested it with the hull LP (`/tmp/rv7_hull3.py`):
- Dropping forest regression 90k x 106 continuous (1,426 s) puts 45,000 x 250 outside the hull.
- Dropping 90k x 355 mixed (1,363 s) puts 70,000 x 180 outside.
- The only hull-safe heavy cells (90k x 106 mixed, 90k x 12 continuous and 90k x 12 mixed) total
  0.18 h. Dropping them would leave forest regression with four 90k cells.

  Designs outside the hull would still gate, so this would not loosen a gate. But it removes the
  top-row evidence that p02c exists to add, for a few minutes of budget.
- Other forest classification cells are not candidates: that pair is the one at risk, so its
  heavy cells are its evidence.

**A resumable partial run is not sound either.** Block 1 and blocks 2-3 would come from different
sessions. Every sealed median would then mix sessions, which is the between-session factor that
3.6 measures and the gate statement excludes.

**Recommended rule (R7-m2):**
1. **A budget-neutral reorder.** The three trim cells are placed in block 3, outside the triple
   draw, so the trim always delivers its 0.22 h.
2. **Keep the 18 h stop as a clean stop.**
   - The attempt is archived and never fitted.
   - Its `sealed.jsonl` is hashed and never opened, so the sealed designs stay sealed. Sealed fits
     print only done lines.
   - The next attempt is a fresh full run from the same `queue.json`.

   The cost of a stop is compute, not evidence.

## 5. Is the plan specific enough for a mechanical runner brief?

Yes, once R7-m1 to R7-m5 are applied. Before them, the runner would have to choose five things:
- which worker runs a set;
- what happens to a trim cell that has already run;
- the heavy class of one sealed thread check;
- how long the downtime before a restart may be;
- which lasso regression cells each candidate is fitted and scored on.

## Findings, with exact text

### R7-m1. Minor: which worker runs a sentinel set is unstated

**Problem.**
- 3.1 says that the parent "restarts [the worker] at every sentinel set". It does not say whether
  a set runs before or after that restart.
- If a fresh worker runs the closing set, heap carry-over within a window is invisible. Risks
  claims that the sentinels would show it.

**Fix.** In 3.1, replace

> `  - Fits run in a worker process that the parent restarts at every sentinel set.`

with

> `  - Fits run in a worker process. A sentinel set between windows runs in the worker that ran the window it closes; the parent then replaces the worker, and the new worker's warm-up precedes the next window's first fit. The same set's readings also open the next window. In the burn-in and in restart settling, one worker runs the sets and is replaced every 30 minutes.`

### R7-m2. Minor: the trim can be spent in block 1, and the projection stop's outcome is undeclared

**Problem.**
- The trim cells enter the heavy triple draw. In expectation, a third of the 0.22 h has already
  run when the projection is taken.
- The plan does not say what a stopped attempt leaves behind, or how the next attempt starts.

**Fix.**
- **In 3.2,** in the Allocation bullet, insert before "Sort them":
  > `The three trim cells of 3.4 are taken out of the draw and placed in block 3, shuffled into its order with its light cells; the other 39 are allocated as follows.`
- **In 3.4,** replace "Together they save about 0.22 h." with:
  > `Together they save about 0.22 h. They are allocated to block 3 (3.2), so the trim always removes them.`
- **In 3.4,** after "If the projection still exceeds 18 h, stop." add:
  > `A projection stop ends the attempt cleanly. Its records are archived under p02c-attempt-<i>/ and nothing in them is fitted. Its sealed.jsonl is hashed and never opened, so the sealed designs stay sealed. The next attempt is a fresh run (new burn-in, all three blocks) from the same queue.json. It never resumes the stopped attempt, because block 1 and blocks 2-3 would then come from different sessions.`
- **In 6,** replace the bullet "A long burn-in can trip the projection stop." with:
  > `- **A long burn-in can trip the projection stop.** At p02b speeds the plan is 15.3 h after the burn-in, and the trim saves 0.22 h. So the stop fires when the burn-in exceeds about 2.9 h at p02b speed, or when block 1 runs about 1.125x slower than p02b after a 1 h burn-in. No second trim tier is declared. By the hull LP, dropping forest regression 90k x 106 continuous or 90k x 355 mixed puts 45,000 x 250 or 70,000 x 180 outside the hull, and the hull-safe heavy cells total only 0.18 h. The stop is kept and ends the attempt cleanly (3.4). A burn-in can also end on a stable slow phase that later speeds up. The window discards and the 25% stop then end the attempt in the same way.`

### R7-m3. Minor: one sealed-file cell is booked as a heavy grid cell

**Problem.**
- `budget.py` adds the sealed thread checks with `sealed=False`. The forest regression 15,000 x 180
  check at k = 4 (about 63 s wall) therefore lands among the 43 "heavy grid" fits, measured once.
- 3.2 correctly requires three measurements for every sealed-file cell. The counts, the allocation
  and `heavy.json` would follow the budget instead.
- The 60 s threshold also needs a unit: it is wall time, which is about 1/4 of CPU for forest at
  k = 4.

**Fix.**
- **In 3.2,** replace "That includes the 10 forest sealed cells of 60 s or more (3.4)." with:
  > `That includes the 11 forest sealed-file cells estimated at 60 s of wall time or more: the 10 sealed designs listed in 3.4 and the forest regression 15,000 x 180 sealed thread check at k = 4 (about 63 s).`
- **In 3.2,** replace "Heavy cells are forest grid fits estimated at 60 s or more." with:
  > `Heavy cells are forest grid fits estimated at 60 s of wall time or more.`
- **In 3.2,** replace "The 43 heavy grid cells are measured once." with:
  > `The 42 heavy grid cells are measured once.`
- **In the 3.4 table:**
  - replace the row "forest sealed cells of 60 s or more, three times (10 cells, 30 fits) | 2.9"
    with "forest sealed-file cells of 60 s or more, three times (11 cells, 33 fits) | 3.0";
  - replace "heavy grid cells, once (43 fits) | 3.2" with "heavy grid cells, once (42 fits) |
    3.2".

  The total stays about 16.3 h.
- In the Response to review 6, R6-M2 row, "10 cells ... 30 fits, 2.9 h" becomes "11 cells
  (including the forest regression 15,000 x 180 thread check at k = 4), 33 fits, 3.0 h".

### R7-m4. Minor: downtime before a restart is unbounded, so a crash-resume can mix sessions

**Problem.**
- Downtime is excluded from the clock, and nothing bounds it.
- A resume days later, or after a VM reboot, passes if the 20-minute medians fall within the set
  band. The attempt then spans sessions, which is what 3.6 measures and the gate excludes.

**Fix.** In 3.1 Restart, insert as the first bullet:

> `  - A restart begins within 2 h of the ledger's last line and on the same VM boot (the same /proc/sys/kernel/random/boot_id); otherwise the attempt stops and the next attempt is a fresh run (3.4), because a later resume would mix sessions.`

### R7-m5. Minor: the cells each lasso regression candidate is fitted and scored on are ambiguous

**Problem.**
- Rule S scores "cells with kappa ≥ 2, and with kappa ≥ 1.25 when LR2 is scored for the
  extension". The extension requires "LR2 wins rule S". The plan does not say whether LR1 is
  scored on the same cells in that comparison.
- The kappa 1.1 cells have no stated role. If they enter the fit, their 1/(kappa - 1) = 10
  leverage sets e from a region that is never priced.

**Fix.**
- **In section 2, Lasso regression,** add after the "Sealed extension gates" bullet:
  > `- **Fitted and scored cells.** Rule S first compares LR1 and LR2, each fitted on and scored on the grid cells with kappa ≥ 1.25. If LR2 wins and passes the kappa rule, it ships with the range kappa ≥ 1.25. Otherwise rule S is applied again to LR1 and LR2, each refitted and scored on the cells with kappa ≥ 2, and the winner ships with the range kappa ≥ 2. The kappa 1.1 cells enter no fit; LR2's predicted over measured on them is reported only.`
- **In Rule S, Cells scored,** replace the Lasso regression bullet with:
  > `  - **Lasso regression:** as stated under Lasso regression (fitted and scored cells).`

### Nit (no review needed)

- **In the Response to review 5, M1 row,** append "(superseded by R6-M2: sealed-file cells are
  measured three times)", so that a runner reading the table does not take "twice (sealed)" as
  current.

## Widening

None found.
- 1.5x, `SPREAD`, the v0 and kappa ladders, the 1.05 / 1.10 / 1.20 bands, the 25% stop, the 18 h
  projection stop and the 20 h stop are unchanged.
- R7-m2 and R7-m4 add stops; they relax none.
