# X138 plan A1, review 10: revision 7 draft (state-adjusted timing)

Reviewer: Opus, medium, independent of the draft. Scope: `plan-a1-rev7-draft.md` (at 4f802531)
against `plan-a1-rev6.md` rev 6.4 and reviews 5-9. Data read: `grid.jsonl`, `sentinels.jsonl`,
`progress.jsonl` of attempts 1-3 (branches `claude/x138-calibrate-c`, `-d`, `-e`), and
`queue.json` and `heavy.json`. No `sealed.jsonl` was opened, read or hashed. The scratch scripts
were in `/tmp` and have been deleted.

**Verdict: ready after named changes.** These are findings 1-3 (major) and the wording in 4-7.
The design is sound. Estimating the window state from the complete-block repeats is better
than judging a window on two 40 s sets, and the numbers in the draft reproduce. The changes
below are about whether the declared checks can run, false stops early in block 2, and windows
that the top-up cannot make estimable.

## Numbers reproduced

I reimplemented the model of section 2 (Huber alternating means, cut 1.5 robust sd, reweighting
every 10 sweeps, 200 sweeps) and the parity split by cell.

| quantity | draft | this review |
| --- | --- | --- |
| attempt 3 windows 5-8, pooled state | 0.975, 0.963, 1.019, 1.043 (of mean) | 0.978, 0.966, 1.022, 1.047 (of median): same ratios |
| attempt 3 windows 0-4 (joint fit) | 0.975-1.005 | 0.976-1.005 |
| attempt 1 (joint fit) | 0.930-1.053 | 0.930-1.053 |
| attempt 2 (joint fit) | 0.945-1.027 | 0.945-1.027 |
| a3 w5-8 held-out stratum rms (8+ fits): raw / sentinel / grid state | 0.031-0.035 / 0.049-0.052 / 0.022-0.024 | 0.031-0.035 / 0.049-0.052 / 0.022-0.024 |
| attempt 1: raw / grid state | 0.037-0.040 / 0.023-0.026 | 0.037-0.040 / 0.023-0.026 |
| attempts 1-3 as one run: raw / adjusted | 0.140-0.141 / 0.021-0.027 | 0.125-0.126 / 0.021-0.026 |
| same at 20+ fits: rms, largest, strata | 0.020, 0.042, 37 | 0.020-0.021, 0.046, 55 (both directions) |

The small differences (raw rms on the pooled row, stratum counts, and attempt 1's member range,
which is 0.902-1.107 in a single-attempt fit) change no conclusion. Attempt 3's windows 5-8 share
**no** cell with any other window of any attempt: 340 cells, 0 shared. Finding 4 follows from
this.

## Findings

### Major

1. **V2 cannot be evaluated at its declared size in a full run, so as written it cannot fail.**
   I counted light single-thread repeat cells per block from attempt 3's block 1, by member and
   size class, and multiplied by three blocks. Held-out fits per third of windows, per
   direction:
   - boosting: 71 (under 1 s), 78 (1-10 s), 25 (over 10 s);
   - lasso: 78, 48, 28;
   - forest: 34, 49, 32.

   No group reaches 100. Pooling both directions doubles these, but every over-10-s group,
   lasso's included, still falls short. So section 6's "a full run has several hundred fits per
   group" is wrong for the quantity V2 tests. The one group with a known problem would never be
   tested.

   What to do with the +0.051: **do not move the threshold.** That value is the only evidence
   that V2 can detect anything. It saw a real slope of 1.22-1.29 for lasso fits over 10 s, at a
   22-37% state spread. Inside the band the same slope costs at most about 0.25 x log 1.10, about
   2.4%. That is under a tenth of the 1.5x log tolerance.

   Replace V2 with a check that runs at the sizes a full run gives, and that scales with what is
   at stake:
   - pool both directions, per (member, size class);
   - regress the held-out residual on `log S`, which gives a slope `b`;
   - fail when `|b - 1| x max_w |log S(w, m)|` exceeds log 1.03, with at least 50 held-out fits
     per group;
   - report, but do not test, smaller groups.

   The statistic's noise falls with the realized state range, roughly 0.07 x (max/sd of log S)
   / sqrt(n), about 0.014 at n = 150. So a stable run does not fail it, and a run with a large
   spread and a wrong slope does.

   Add the mutation control that CLAUDE.md asks for. On the final data, also run V2 with one
   size class left unadjusted, and V1 with the table inverted. Record in the frozen file whether
   each one failed. If the V2 mutation does not fail, the frozen file says that the run's spread
   was too small for V2 to have power, and states the 2.4% bound. My mutation runs show that V1
   *can* fail. On attempt 3's windows 5-8, at 20+ fits, its rms is:
   - inverted table: 0.063-0.074;
   - squared table: 0.042-0.061;
   - permuted table: 0.043-0.059;
   - no adjustment: 0.031-0.034;
   - correct table: 0.020-0.024.

   **V1's 0.03 is acceptable** as declared. Its margin over the noise floor is about 1.3x, and a
   full run gives roughly 50-70 qualifying strata, so the rms is well estimated.

2. **The early state check can stop a good run on estimation noise.** At the first check, early
   in block 2, a block-1 window is estimable on 20 pooled repeat fits. That gives a state with an
   se of about 0.025-0.03, on top of a true window sd of 0.03-0.05. A window then lands outside
   1.10 on noise alone with probability about 4-11%. With about 10 estimable windows,
   P(3 or more excluded) is up to about 0.1. That is a 14 h class of loss, coming from the rule
   that replaced the one that failed for exactly this reason.

   Count a window toward the 25% stop only when its pooled repeat count is 60 or more, which
   puts the se near 0.015. Alternatively, count it only when its estimate lies beyond the band by
   at least one se. Exclusion and top-up still use the plain band at the final fit. Add a
   smoke-test case in which noise alone must not stop the run.

3. **Some windows cannot be made estimable by the top-up as specified.** I simulated windows
   from `queue.json` (`est_s` x 0.89, 30-minute boundary, no reruns). That gives 24 windows:
   - 5 with a member under 20 repeat fits, which take the pooled fallback;
   - 1 not estimable: block 3's tail stub, with 6 repeat fits in 69 s. Every block ends with a
     stub of random size, because a set runs after the last fit of each block.

   A top-up window holds only the fits of the excluded windows. A rerun stub, or a rerun
   heavy-dominated window, is again short and is again not estimable. The one round then fixes
   nothing. A heavy grid cell in such a window is dropped, and the hull is recomputed.

   Fix: pad each top-up window, and any block-tail window, with filler light repeat fits until
   it has at least 20 per member. Draw them from a declared stream, for example
   `x138-p02c-requeue` with parts ("filler", window). The filler is used by the state model only
   and never enters a cell median. Alternatively, a block's final window absorbs the remainder
   when the queue estimate of the remainder is under 10 minutes. Either way, decide it from
   queue estimates before launch.

### Minor

4. **Attempt 3's counterfactual is overstated.** Windows 5-8 are disconnected from windows 0-4,
   so the grid cannot place them relative to each other. "Within 4% of the rest" (1.2) and "all
   nine of its windows would have been retained" (9) are shown only *within* each group. The
   sentinel sets, which read 0.95-1.05 apart from the two spell-hit sets, support the claim. The
   grid model does not. Reword both and cite the sets. (In a full run, blocks 2-3 connect
   everything, as 3.5 says.)

5. **Sealed-file cells with 2 measurements are a deviation from review 6 M2.** The top-up's
   2-of-3 rule relaxes rev 6.4's "every sealed-file cell is measured three times". It is
   acceptable, because it applies only after a window fails twice and no design is dropped. Name
   it as a declared deviation from M2. Also say that rev 7 keeps every in-window spell, as rev
   6.4 kept those inside passing windows. At `--final`, print each sealed cell's three (or two)
   adjusted measurements, so that a cell with two spell hits is visible.

6. **Keep the raw rule, and make it mandatory.** Decide question 10.3 now. Define "raw" as
   sealed medians over retained windows *without* the adjustment, against the same frozen
   predictions, with no second fit. A pair must then pass both. That makes the adjustment unable
   to rescue a pair: it can only tighten the gate. Normalization does not widen the 1.5x
   tolerance or any range.

   The re-centred band does change what the attempt accepts as a usable machine state. It moves
   from "near a 40-minute burn-in sample" to "near the run median". No sealed p02c record has
   been read, so this is a change of measurement conditions, which the header permits, and not
   a widening to pass.

7. **Wording for the gate statement and SPREAD.**
   - Keep "on each untouched sealed design" and "one attempt (the calibration machine)" in the
     new gate sentence.
   - Put `a(m)`, the median state against the burn-in, into the `SPREAD` docstring line next to
     [min S, max S] and the spell sizes. Otherwise a run that sat wholly in a slow phase ships a
     price whose level the docstring does not explain.
   - On these conditions, "the price is CPU seconds at the median state of the attempt's
     retained windows" is honest.
   - `SPREAD = 3.0` still covers 1.5 x 1.37 = 2.06.

8. **The checks validate less than the adjustment touches.** V1 and V2 test light,
   single-thread grid records. Heavy grid cells, sealed fits and k = 2 or 4 fits are adjusted by
   assumption.
   - In the simulation, 6 of 24 windows spend 1,300 s or more in fits of 60 s or more. Their
     state comes from the few minutes of light fits around those fits.
   - This is disclosed in section 8 and is small against 1.5x.
   - The frozen file should say which records V1 and V2 cover.

   Without shrinkage, a 20-fit stratum carries an adjustment error of about 0.02-0.025. On a
   median of three it is about 0.015, which is negligible. No shrinkage is needed.

   Leakage: none. The table is built from grid and progress records only, `p02c_state.py` never
   opens `sealed.jsonl`, and the table and its hash are in `p03c-frozen.json`, which is committed
   before `--final`.

9. **`--final` wording.** "Refuses a sealed record whose window has no entry" should apply only
   to retained windows. Sealed records in discarded, crash or `state_exclude` windows are
   ignored, as before, and are not refused.

10. **Budget and late failure.**
    - The arithmetic checks: 1.0 + 14.08 x (0.86-1.20) + 0-1.0 = 13.1-18.9 h.
    - The 18 h projection does not include the top-up. At 1.20x, a projected 17.9 h plus a 1 h
      top-up plus one reboot (1.2-2.5 h) crosses the 20 h stop. State this in section 7.
    - V1 or V2 can fail only after about 14 h. Compute V1 at the end of block 2, on the data
      then available, and stop on a failure there. That saves about 5 h, and a failure that
      late is not one the final data would reverse.

11. **The restart comparison still uses the burn-in reference** (draft 3.6), while section 2
    argues that this reference is a poor centre. This is conservative and coherent: restarts are
    rare, and a refused restart loses only the attempt. Accept it unchanged, but say why in 3.6.

12. **Shared code and counters.** `close_window`'s `set_flag`, and the requeue that remains for
    other-CPU discards, should keep the rev 6.4 records unchanged, so the stop count and the
    projection still read them. The 25%-of-estimable stop counts `discarded` windows but not
    `crash` or not-estimable windows. Say so explicitly.

## Answers to section 10

1. **Anchor:** attempt median. Report `a(m)` (finding 7).
2. **V1:** 0.03 as declared. **V2:** replace it as in finding 1, with a declared minimum of
   50 held-out fits per group and the mutation control.
3. **"Passes adjusted, fails raw ships unpriced":** keep it and make it mandatory (finding 6).
4. **One top-up round:** enough with filler (finding 3). **The 2-of-3 rule for sealed-file
   cells:** acceptable as a named deviation from M2 (finding 5).
