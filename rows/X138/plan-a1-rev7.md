# X138 plan A1, revision 7.2: state-adjusted timing, run on the laptop

Status: for the runner. Revision 7.0 is the draft `plan-a1-rev7-draft.md` with every finding of
review 10 resolved; revision 7.1 resolves review 11 (both tables at the end): the slope check
is reported and gates nothing, section 7's hours are corrected, and the 20 h stop inside the
top-up cuts the top-up and finalizes (3.6). Revision 7.2 moves attempt 4 to the laptop, as Eric
chose on 12-12 after three stopped cloud attempts (section 12); the design is unchanged. It changes section 3.1 (windows, discard, requeue, stop
rules), 3.5 and the header's gate statement of `plan-a1-rev6.md` rev 6.4. Everything else in
rev 6.4 stands. The harness (`p02c_calibrate.py`, new `p02c_state.py`) and `p03c_fit.py` carry
rev 7.1. No `sealed.jsonl` was opened: this plan reads only `grid.jsonl`, `sentinels.jsonl` and
`progress.jsonl` of attempts 1-3 (`claude/x138-calibrate-c`, `-d`, `-e`) and `queue.json`. The
scratch scripts were in `/tmp` and are deleted; section 6 gives the method so the numbers can be
recomputed.

**What the gate is, and what changed in rev 7.**
- **Unchanged:** the tolerance (1.5x), the six (member, task) pairs, every range, ladder and
  threshold, `SPREAD = 3.0`, the band numbers 1.10 and 1.20, `queue.json` and every seed.
- **The rev 7 gate reads:** every pair is within 1.5x of CPU seconds measured interleaved with
  the calibration fits on the calibration machine, in the same windows, on each untouched sealed
  design, with both sides stated at the attempt's median state by a table fixed before
  unsealing, and also within 1.5x on the unadjusted measurements.
- **"The calibration machine"** is one attempt of p02c: one launch, one burn-in reference, one
  CPU model and core count, across VM boots as in rev 6.4.
- **What changed:** the measurement conditions, not any tolerance. A window is judged by its
  state, estimated from the grid's repeated cells, and not by its two 40 s sentinel sets. No
  sealed p02c record has been read, so this is a change of conditions, which rev 6 permits, and
  not a widening to pass. The adjustment can only tighten the gate, because a pair must pass on
  raw values too (2, "raw-also rule").
- A pair that misses ships unpriced. Other machines and sessions stay with `SPREAD = 3.0`.

## 1. Diagnosis

**Attempt 3** stopped at 6.07 h of run clock with windows 5, 6 and 8 of 9 discarded. 1,060 of
block 1's 1,069 fits had run at least once; 359 of the 1,419 fits were reruns. Pace: 0.89x the
queue estimate.

1. **The two failing sets caught spells shorter than a set.** Readings per fit, over the
   reference (boosting, forest, lasso; three fits each, in run order):

   | set | clock | boosting | forest | lasso |
   | --- | --- | --- | --- | --- |
   | closes window 5 | 4.51 h | 1.01 1.00 0.97 | 1.06 1.23 1.18 | 1.32 1.31 1.04 |
   | closes window 8 | 6.07 h | 1.08 1.11 1.28 | 1.31 1.29 1.41 | 1.75 1.30 1.19 |

   The slowdown starts and ends inside a 30-40 s set. It is not member-specific: it hits
   whichever fits run during it. The first repeat fits of window 6, seconds after the first
   set, read -3% to +8% of their cell medians. The other seven sets read 0.95-1.05.
2. **The windows themselves were not slow, as far as either instrument can tell.** Attempt 3's
   windows 5-8 share no grid cell with windows 0-4, or with any window of attempts 1 and 2
   (340 cells, 0 shared; review 10). So the grid places them only against each other: 0.975,
   0.963, 1.019 and 1.043 of their own mean. Windows 0-4, tied to attempts 1 and 2 through
   shared cells, span 0.975-1.005 of theirs. The grid cannot compare the two groups. The
   sentinel sets can: apart from the two spell-hit sets, all seven read 0.95-1.05 of the
   reference. On that evidence the rule discarded windows that were not slow.
3. **What did change after 5.3 h is the rate of short spells.** Share of repeat fits more than
   15% above their cell median, in 5-minute bins: 0-9% from 4.0 to 5.3 h (mostly 0, one bin at
   9%), then 10-20% in six of the eight bins from 5.3 to 6.0 h. The window medians moved by only
   +2% to +4%. In the burn-in 0.4% of sentinel fits were above 1.15 and no set of 126 would have
   failed; in the nine window sets 11 of 81 fits were.
4. **Two sets cannot measure a window.** A set's reading has a log-sd of 0.033-0.057 per member
   in the burn-ins of attempts 2 and 3 (0.015-0.021 in attempt 1, which the band's false-fail
   rate assumed). Window states vary with an sd of 0.03-0.05. The index "mean of the opening
   and closing set" correlates with the grid's window state at 0.31 in attempt 1 and -0.02 in
   attempt 3's windows 5-8. Sets do track large shifts: across the three attempts (states 30%
   apart) the correlation is 0.95 with slope 0.82.
5. **Real state does move, by steps of 5-8%.** Attempt 1: window states 0.930-1.053 of the
   median (the "12-16% slow phase" of rev 6.3 is this 12% range). Attempt 2: the closing set of
   window 3 read 0.92, 0.91, 0.89 with all nine fits consistent, and the next window's 34 grid
   fits ran at 0.945 against 1.02 before: a real step of about -7%, correctly seen, and it sat on
   the 1/1.10 edge. Relative to its own first window, attempt 1's windows 3-5 are at 1.11-1.12.
6. **Between sessions the state differs by member.** Attempt 1 ran at 1.22-1.37x attempt 3 by
   (member, task) on shared grid cells; the sentinel references differ by 1.35, 1.30, 1.19.

**Conclusion.** Two things defeat the rev 6.4 rule on this VM, and neither is a measurement
fault that discarding repairs. Short spells make a 40 s set fail at random once the VM is in a
noisy phase, and discarding the window removes none of the spells from the grid fits. Real
state steps of 5-8% put windows near the edge of a 1.10 band centred on a 40-minute burn-in
sample. A discard rule can't finish 18 h under either. The grid itself measures each window's
state far better than the sets do.

## 2. Design

The complete-block design already repeats every light cell, triple and sealed-file cell once
per block, in independent random orders. So every window shares cells with many windows of the
other blocks. Rev 7 uses those repeats to estimate each window's state, and adjusts for it
instead of discarding on two set readings. The model, the band test and the checks are in
`p02c_state.py`, which the harness and `p03c_fit.py` both import and which never opens
`sealed.jsonl`.

- **State model.** On `grid.jsonl` only, single-thread (k = 1) records only, cells with records
  in two or more windows of status `pass`; filler fits included (3.4): `log cpu = theta_cell +
  sigma_(window, member) + error`, fitted on the largest connected set of windows by alternating
  weighted means with Huber weights (cut 1.5 robust sd, scale 1.4826 x MAD, reweighted every 10
  sweeps, 200 sweeps). Short spells fall in the Huber tail.
- **State.** `S(w, m) = exp(sigma(w, m) - median over windows of sigma(., m))`. The anchor is
  the attempt's median window, per member.
- **Estimable.** A (window, member) needs 20 or more repeat fits. With fewer, the member takes
  the window's pooled effect (the same model with one effect per window) if the window has 20
  or more repeat fits in all. Otherwise the window is not estimable.
- **Standard error** of a state: the larger of the model's residual scale and the group's own
  (1.4826 x MAD of its residuals), over the square root of its Huber weight sum. A noisy window
  is therefore not "certain" on a large count alone. It is used only by the stop rule (3.3).
- **Band, numbers unchanged.** A window is excluded when the median over members of `S(w, m)`
  is outside [1/1.10, 1.10], or any `S(w, m)` is outside [1/1.20, 1.20].
- **Adjustment.** Every retained record, in the grid, the triples at every k and the sealed
  file, has its CPU and wall time divided by `S(w, m)` of its window and member. A cell's value
  is the median of its adjusted measurements. After exclusions the table is re-anchored on the
  retained windows' median (the shift is recorded).
- **Sealed fits are adjusted the same way.** The state table comes from grid records only and
  is frozen, with a hash, before `--final`. Sealed and grid fits share windows, so both sides
  of the gate are stated at the same state.
- **Validity checks, on grid records only, before the freeze.** Split the repeated cells in two
  by the parity of the first byte of SHA-256 of the cell key. Estimate states on one half,
  adjust the other, centre each held-out cell on its own mean; do both directions.
  - **V1.** Over (window, member) strata with 20 or more held-out fits, the medians of the
    held-out residuals have an rms of at most 0.03, and none is outside [1/1.10, 1.10]. Run at
    the end of block 2 on the data then available (3.5) and again at the freeze.
  - **Slope check (replaces the draft's V2), a reported diagnostic since rev 7.1.** It gates
    nothing (review 11): regression dilution from the noisy held-out `log S` biases `b` toward 0,
    so a correct table failed it in 14 of 20 simulated null runs, and no slope estimator at
    these sizes can gate at this tolerance. The raw-also rule already stops a wrong slope from
    passing a pair; at most it misstates the price level by the few per cent review 10 bounded.
    The frozen file records it as follows. For each member and size class (cell median CPU
    under 1 s, 1-10 s, over 10 s), both directions pooled: the Huber slope `b` of the
    cell-centred held-out raw log CPU on the held-out `log S`. Fail when
    `|b - 1| x max over retained windows |log S(w, m)|` exceeds log 1.03, in a group with 50 or
    more held-out fits; smaller groups are listed only. The outcome is recorded with `b`, the
    reach and the statistic.
  - **Mutation controls, recorded in the frozen file.** V1 is rerun with the table inverted
    (`1/S`), and the slope check with each tested size class left unadjusted (target slope 0
    instead of 1). Each mutation is recorded with whether it failed. If no slope mutation fails,
    the frozen file states that the run's spread gave the slope check no power and that a slope
    within attempt 1-3's 0.81-1.29 costs at most about 2.4% inside the band (review 10, finding
    1). The mutation outcomes gate nothing: the raw-also rule bounds what an unpowered check
    could let through.
  - **Coverage, stated in the frozen file:** V1 and the slope check test light, single-thread
    grid records. Heavy grid cells, sealed fits and k = 2 or 4 fits are adjusted by assumption
    (section 8).
  - **If V1 fails:** no freeze, no `--final`, nothing fitted. The attempt is
    reported as not adjustable. The raw medians are not used as a fallback.
- **Raw-also rule, mandatory.** `--final` computes each ratio twice with the same frozen
  predictions and no second fit: on adjusted sealed medians and on raw sealed medians (the same
  retained windows, no adjustment). A pair passes only if both are within 1.5x. The thread check
  is held to the same rule, and a witness counts as passing only if both pass, and as outside if
  either leaves its band. The adjustment can therefore only tighten the gate.

**What the numbers mean.**
- **The shipped price** is CPU seconds on the calibration VM at the median state of the
  attempt's retained windows. It is no longer "at the burn-in state".
- **The band keeps its width.** Rev 6.4 accepted states in a 21% span around the burn-in
  reference and let the spread inside it into the measurements. Rev 7 accepts the same span
  around the attempt's median and removes the spread inside it. The centre moves from a
  40-minute sample to the whole run. That changes what the attempt accepts as a usable machine
  state, and it is why attempt 1 would have been retained (point 5 above). It does not change
  what passes the gate.
- **`SPREAD`** is unchanged at 3.0, and still covers 1.5 x 1.37 = 2.06. Its docstring line gains
  the measured facts, filled from the frozen file:
  > Within the calibration attempt the machine state ranged over [min S, max S] by member, and
  > short spells of 1.2-1.75x occurred (share of fits beyond 1.15x per window: [spell share]).
  > The price is at the attempt's median state, which sat at a(m) = [values] of the burn-in
  > reference. Between sessions on the same VM type states differed by 1.22-1.37x by member. A
  > user's fit in a slow spell reads above the price.

**Options weighed and not taken.**
- **Normalize by the adjacent sets.** On held-out repeats it is worse than no adjustment in
  attempt 3 (stratum rms 0.049-0.052 against 0.031-0.035 raw) and about equal to the grid
  model in attempt 1. A set reading is noisier than the effect it would remove.
- **Denser sets or shorter windows.** More sets raise the discard rate under an unchanged
  band while spells last seconds. Median-of-several-sets would work against spells but not
  against the 5-8% steps.
- **Interleaved reference fits in the window worker.** The grid's repeats are already about
  100-180 interleaved reference fits per window. Attempt 1's in-worker sets are the only
  evidence on in-worker sentinels, and they did not track the grid.
- **Anchor at the burn-in reference.** It needs the sentinel level, and attempt 1 would then
  have lost windows 3-5 of 8 to a true 11-12% step, a stop under the 25% rule.
- **The draft's V2** (slowest third minus fastest third, 100 fits per third). A full run gives
  25-78 fits per third per direction (review 10), so it could never fail. Its threshold is not
  moved to make it run; it is replaced.

## 3. Harness rules (`p02c_calibrate.py`, `p02c_state.py`)

1. **Sets.** Burn-in, reference, fresh-worker boundary sets and restart settling are
   unchanged. `close_window` records the set rule's verdict as `set_flag` on the rev 6.4
   `window_close` line and no longer discards on it. Status is `pass`, `discarded` (other-process
   CPU above 5%, unchanged, with the rev 6.4 requeue and records) or `crash` (unchanged).
2. **In-window spells are kept,** as rev 6.4 kept those inside passing windows. The frozen file
   reports the share of fits beyond 1.15x of their adjusted cell value per window; it does not
   gate.
3. **State check and stop (review 10, finding 2).** At every window close the parent fits the
   state model on the pass windows so far and classifies each window: estimable or not; inside
   the band or excluded; and, if excluded, **certain** when its pooled repeat count is 60 or more
   or its pooled estimate lies beyond the band by at least one se.
   - Stop when, with 8 or more windows in the denominator, the certain exclusions plus the
     `discarded` windows exceed 25% of the estimable plus `discarded` windows. 25% and 8 are
     rev 6.4's numbers.
   - `crash` windows and not-estimable windows count in neither numerator nor denominator. An
     excluded window that is not certain counts in the denominator only.
   - Exclusion and the top-up use the plain band at the final fit; certainty only gates the stop.
   - Each check writes a `state_check` line to the ledger (estimable, excluded, certain,
     not estimable, discarded).
4. **Filler (review 10, finding 3).** Before a window's closing set, the parent counts each
   member's repeatable k = 1 fits in it. A member short of 20 is padded with filler fits until
   it has 20.
   - Filler cells are block 1's light k = 1 grid cells that are queued in every block and not
     part of a thread triple, with a queue estimate of at most 2.0 s (pools: 137 boosting, 83
     forest, 165 lasso cells). The draw uses the new stream `x138-p02c-filler` with parts
     (window, member).
   - A filler fit is a grid record with `filler: true` and id `f<window>:<cell>`. It feeds the
     state model only and never enters a cell median, a hull or a projection.
   - Decided from queue estimates before launch: at attempt 3's pace (0.89x), 24 windows, of
     which windows 0, 10, 19, 21 and 23 need filler (the block tails and heavy-dominated
     windows); 131 filler fits, about 0.03 h.
5. **V1 at the end of block 2 (finding 10).** V1 runs on the pass windows of blocks 1-2. A
   failure stops the attempt (`STOP: V1 failed at the end of block 2 ...`). If no direction has
   a stratum of 20 held-out fits, the check is "not evaluable", logged, and runs again at the
   freeze.
6. **Top-up.** After block 3 the parent writes `state_exclude` lines for the excluded and
   not-estimable windows and reruns their fits (fillers excluded) as block 4, in an order drawn
   from `x138-p02c-requeue` with parts ("topup", 1), ids `t:<original id>`, under the same window,
   set and filler protocol. One round. **Rev 7.1 (review 11):** if the 20 h run clock is reached
   inside block 4, the parent writes a `topup_cut` line, pads and closes the open window as
   usual, drops the rest of block 4 and goes on to the final state; the excluded windows stay
   excluded and the measurement rule (3.7) decides. A restart after `topup_cut` skips settling
   and only finalizes. Before block 4 the 20 h stop is unchanged.
7. **Final state.** The parent fits the state model a last time on all pass windows.
   - The candidates are the pass windows not in `state_exclude`. If they are not one connected
     set through shared cells, the attempt stops. By design they are once block 2 has run.
   - Retained windows are the estimable candidates inside the band; the table is re-anchored on
     them. A `state_final` line records the retained windows, the excluded windows and the SHA-256
     of the table. `p03c_fit.py` recomputes the table and refuses a mismatch.
   - Measurement rule: a light grid cell or a sealed-file cell needs 2 or more retained
     measurements, a heavy grid cell 1. A grid cell without them is dropped (a `drop` line) and
     the hull check rerun (`hull_after_drop`, as after a trim, 3.4 of rev 6.4). A sealed-file cell
     without them stops the attempt. No sealed design is ever dropped.
   - **Declared deviation from review 6 M2.** Rev 6.4 measures every sealed-file cell three
     times. Rev 7 accepts two retained measurements for a sealed-file cell whose third fell in a
     window excluded twice (block 1-3 and top-up). Three are always queued. This relaxes M2 only
     after a window fails twice, and drops no design; `--final` prints each sealed cell's
     measurements so that a cell with two spell hits is visible.
8. **Projection.** The single projection after block 1 adds a top-up reserve of 0.5 h to the
   remaining queue estimate. The 18 h limit and the trims are unchanged.
9. **Restarts and reboots** are unchanged, including the settling comparison with the burn-in
   reference. That reference is a poor centre for the band (section 2) but a sound test that a
   restarted machine is the same machine: restarts are rare, and a refused restart loses only
   the attempt (finding 11). A new host inside the band shows as a step in `S`, and is adjusted.
10. **Diagnostics only:** per fit, user and system CPU separately and minor page faults (from
    `resource.getrusage` in the worker), to tell kernel memory work from contention.
11. **Ledger.** New lines: `state_check`, `v1_block2`, `state_exclude`, `topup`, `state_final`,
    `drop`, `hull_after_drop`, `topup_cut` (rev 7.1); fit lines gain `filler`. The rev 6.4 lines are unchanged, so the
    discard count and the projection read them as before. The launch line records
    `harness: plan-a1-rev7.md rev 7.1` and the rev 7 configuration. `queue.json` keeps its
    `plan` field (`plan-a1-rev6.md rev 6.2`); it is not regenerated.
12. **Seed streams.** New: `x138-p02c-filler` (filler draws). Dry-run only:
    `x138-p02c-smoke-noise` (injected per-fit noise; a real queue refuses `--inject`). The top-up
    uses the existing `x138-p02c-requeue` with new parts ("topup", 1). Every rev 6.4 stream and
    seed is unchanged.

## 4. Fit rules (`p03c_fit.py`)

1. `p03c_fit.py fit` requires a finished run with a `state_final` line, recomputes the state
   table on the pass windows, and refuses when the retained windows or the table hash differ,
   when the candidates are disconnected, or when V1 fails (the slope check is reported only,
   rev 7.1). It writes no frozen file then.
2. `cells_of` takes retained windows (status `pass`, no `state_exclude`), drops the cells in
   `drop` lines, and takes medians of adjusted CPU and wall; it keeps the raw values beside them.
   `n_iter`, prevalence and counts are untouched. The hull check excludes trimmed and dropped
   cells.
3. Thread triples: all three k of a triple are divided by the same `S(w, m)`; the state model
   itself uses k = 1 records only.
4. `p03c-frozen.json` adds `retained_windows`, `dropped`, and a `state` block: the table and its
   SHA-256, the pass windows, the excluded windows, the per-member anchor and re-anchor shift,
   the configuration, V1 and the slope diagnostic with their strata and groups, both mutation
   controls and the power note, the coverage text, the spell share per window, and the level
   `a(m)`: the median over boundary sets of reading over reference, which says where the median
   state sat against the burn-in. `a(m)` is reported and gates nothing. The window-effect
   diagnostic of rev 6.3 (change 4) is replaced by this table; the boot effect is the step in
   `S` between boots.
5. `--final` checks the frozen hash and refuses a frozen file whose state is not valid or whose
   table hash does not match. It applies the frozen table to sealed records by window and
   member. It refuses a sealed record in a **retained** window that has no table entry; sealed
   records in discarded, crash or `state_exclude` windows are ignored, as in rev 6.4. It refuses
   a sealed cell with fewer than 2 retained measurements. It prints, per sealed cell, the windows
   and the raw and adjusted CPU of each measurement, then each pair's adjusted and raw ratio, and
   applies the raw-also rule (section 2).
6. `--state-only` runs the state model and the checks on a records folder without fitting or
   freezing, for sanity checks on earlier attempts (section 6).

## 5. Unchanged

- The 1.5x tolerance, the six pairs, every range, ladder, v0 and kappa rule, the witnesses' bands
  and `SPREAD = 3.0`.
- The band numbers 1.10 and 1.20, the 25% stop from 8 windows, the 5% other-CPU rule, the 18 h
  projection, the trims, the 20 h stop before the top-up (3.6 cuts the top-up instead), the
  restart limits and gaps.
- `queue.json`, `heavy.json`, all seeds, the designs, the sealed set and its handling (hash at
  the end, opened only by `--final`).
- The burn-in and its reference. They still decide when the machine has settled and whether a
  restart may resume.
- Sections 2, 3.2, 3.3, 3.6, 4 and 5 of rev 6.4, except that "passing windows" reads
  "retained windows", measurements are adjusted, and the gate applies the raw-also rule.

## 6. Would it have worked: attempts 1-3

Method: all single-thread grid records of the three attempts, each (attempt, window) treated
as a window, the model of section 2 with member-specific effects. Block 1 ran in the same
order each time, so attempts are tied by shared cells; requeues tie windows inside attempts 1
and 3. Attempt 3's windows 5-8 share no cell with the rest and are fitted alone.

| | attempt 1 | attempt 2 | attempt 3 |
| --- | --- | --- | --- |
| windows discarded by the set rules | 6 of 8 | 1 of 4 | 3 of 9 |
| pooled state over the attempt's median | 0.930-1.053 | 0.945-1.027 | windows 0-4: 0.975-1.005; windows 5-8: 0.963-1.043, each group of its own median |
| member states, min-max | 0.924-1.071 | 0.881-1.055 | 0.947-1.059 |
| windows excluded under rev 7, within each connected group | 0 of 8 | 0 of 5 | 0 of 5 and 0 of 4 |

The 0.881 is boosting in attempt 2's last, crash-cut window on 8 fits; it would take the
pooled 0.945 under the 20-fit rule. Attempt 3's two groups cannot be compared by the grid; its
sentinel sets (0.95-1.05 apart from the two spell-hit sets) are the evidence that no window was
slow. In a full run blocks 2-3 connect all windows.

**Harness run on attempt 3** (`p03c_fit.py --state-only --discarded-as-pass` on
`p02c-attempt-3/` of `claude/x138-calibrate-e`, grid, sentinels and progress only): the main
connected set is windows 5-8 (559 repeat records); windows 0-4 are reported disconnected. On
5-8: member states 0.954-1.065, V1 passes (rms 0.020 and 0.023, 10 and 8 strata) and fails with
the table inverted (0.064, 0.069); the slope check passes in 5 tested groups and fails when
class 0 or class 1 is left unadjusted; spell share 2.0-4.8% per window; `a(m)` 1.046, 1.029,
1.017.

Held-out repeats (split by cell, both directions):

| data | state spread | stratum rms raw | stratum rms adjusted | pair log-difference, robust sd, raw to adjusted |
| --- | --- | --- | --- | --- |
| attempt 1 | 12% | 0.037-0.040 | 0.023-0.026 | 0.14 to 0.10-0.11 |
| attempt 3, windows 5-8 | 8% | 0.031-0.035 | 0.022-0.024 | 0.11 to 0.09-0.12 |
| attempts 1-3 as one run | 1.22-1.37x | 0.125-0.141 | 0.021-0.027 | 0.33-0.35 to 0.10-0.11 |

- Strata there have 8 or more held-out fits. At V1's 20 or more: rms 0.020-0.021, largest
  0.042-0.046, 37-55 strata. V1 passes. Review 10's mutations on attempt 3's windows 5-8: rms
  0.063-0.074 inverted, 0.042-0.061 squared, 0.043-0.059 permuted, 0.031-0.034 unadjusted. V1
  can fail, with a margin of about 1.3x over its noise floor.
- The last row is the hard case: two sessions 22-37% apart, a different factor per member,
  and adjusted repeats agree to the single-fit noise. A scalar per (window, member) is enough
  well beyond the band.
- Size classes on that row: the slope of raw time on state is 0.81-1.12 in eight of nine
  (member, class) groups and 1.22-1.29 for lasso fits over 10 s. Inside a 1.10 band that
  leaves at most about 2.4%, under a tenth of the 1.5x log tolerance. The slope check uses all
  held-out fits of a group, not thirds: review 10's counts (25-78 per third per direction) give
  about 150-470 per (member, class) with both directions pooled, so every group, lasso over
  10 s included, reaches the check's 50 with room for a requeue or a short run.
- What this cannot show: a full three-block run, a top-up, or the adjustment of heavy cells,
  which have no repeats. No sealed record was used. The smoke runs (section 9) cover the
  mechanics.

## 7. Budget, 4 vCPU

| part | hours |
| --- | --- |
| burn-in | 1.0 (up to 3) |
| three blocks, 14.08 h of queue estimate at 0.86-1.19x (13.86 h after trims) | 12.1-16.5 |
| filler, about 130 fits | about 0.03 |
| top-up, 0-2 windows | 0-1.0 |
| requeue for other-CPU discards and state fits | under 0.1 |
| **total** | **13.1-18.5 at 0.86-1.19x; about 13.5-14.5 at the pace of attempts 2 and 3 (0.86, 0.89)** |

Each VM reboot adds 1.2-2.5 h. The 18 h projection after block 1 includes a 0.5 h top-up
reserve. Block 1's wall time no longer contains reruns, so the projection is about 1.5 h lower
than under rev 6.4 for the same machine. Corrected in rev 7.1 (review 11): trims save only
0.22 h of estimate, so at attempt 1's pace (1.20x) the projection is 1 + 16.9 + 0.5 - 0.26 =
18.1 h and the run **stops at the projection**, about 6.6 h in; the break-even pace is about
1.19x. Below it the clock reaches at most about 18.5 h without a reboot, so 20 h is crossed
only with a reboot, and then, if it falls in the top-up, the top-up is cut and the run
finalizes (3.6).

## 8. Risks

- **A wasted run is found later.** The state stop can first fire early in block 2, at about 6 h,
  where the set rule stopped at 5-6 h. V1 runs at the end of block 2 (about 10 h) so that only
  a second V1 failure remains for after 14 h.
- **Estimation noise early in block 2** is guarded by the certainty rule (3.3). A run that is
  truly slow in 25% of its windows on few fits stops later than it would on a sharper estimate.
- **The anchor is the run, not the burn-in.** A run that drifts steadily by up to 21% end to
  end is retained and adjusted. The gate is unaffected, because both sides share the table and
  the raw-also rule holds. The price's absolute level then carries that choice, which `a(m)`
  reports in the `SPREAD` docstring.
- **The checks validate less than the adjustment touches.** Heavy grid cells, sealed fits and
  k = 2 or 4 fits are adjusted by assumption. In the queue simulation 6 of 24 windows spend
  1,300 s or more in fits of 60 s or more; their state comes from the light fits around those
  fits. A 20 s spell moves a 60 s fit by up to about 10% and a 500 s fit by about 1%. Lasso fits
  over 10 s may respond about 1.25x as strongly as the member's factor. The frozen file states
  the coverage.
- **Short spells stay in the data.** Light and sealed-file cells take a median of three (or two
  after a top-up), so one hit does not move them; two hits on one cell do. At a 10-20% hit rate
  that is 3-10% of cells in a noisy phase, each off by up to the spell's size. `--final` prints
  each sealed cell's measurements; the spell share per window is reported, not gated.
- **Thread triples** at k = 2 and 4 are adjusted by a state measured at k = 1. All three k of
  a triple run in one window, so the fitted difference keeps its relation, but a state that
  hits four busy threads harder than one is not modelled.
- **A wrong slope is not gated** (review 11). The raw-also rule keeps it from passing a pair;
  the slope diagnostic and its power note are in the frozen file.
- **Cause unknown.** Spells of 1.2-1.75x lasting seconds, clustered in phases, with wall over
  CPU at 1.00-1.01 and other-process CPU at 0.1-0.4%, fit contention from outside the VM
  (a shared core or memory bus). The new per-fit diagnostics may tell.

## 9. Smoke tests (dry queue, `/tmp`, deleted)

The dry queue (`queue --dry`: 48 grid cells, 56, 56 and 59 fits per block, 6 s windows, the
dry state configuration with 4-fit strata) ran to completion under each injection, followed by
`p03c_fit.py fit --smoke` and `--final` on a synthetic dry `sealed.jsonl` written by the dry
run. No real `sealed.jsonl` was opened.

| case | injection | outcome |
| --- | --- | --- |
| A, crash and slow window | crash after 30 fits; window 10 at 1.25x | `RESTART 1` same boot, settled, completed; window 10 retained at S 1.258 and adjusted; 20 filler fits; V1 at block 2 passes; fit: V1 and slope pass, every mutation fails; `--final` prices 4 pairs |
| B, spells and a slow window | slow sentinel set 3; window 5 at 3.0x, window 8 at 1.25x | set flags on windows 2-3 discard nothing; window 5 excluded, topped up as block 4 (23 fits); 33 filler fits; 11 windows retained; `--final` passes, ratios 0.913-1.108, raw ratios and per-cell measurements printed |
| M, raw-also rule | sealed boosting records in 3 windows x1.8 with the frozen S x1.8 | boosting regression adjusted 1.108, raw 0.526: fails, ships unpriced |
| freeze refusal | V1 and slope check forced to fail (rev 7.0; under 7.1 only V1 refuses) | `REFUSED: state model checks fail`, no frozen file; `--final` refuses a smoke frozen file |
| T, top-up cut (rev 7.1) | case B with `hard_h` 0.0455 | `TOPUP CUT` inside block 4; window 11 padded and closed pass; block 4 ends; final state retains 11; `RUN COMPLETE`; fit and `--final` run |
| T2, restart after the cut (rev 7.1) | case T's ledger cut at `topup_cut`, relaunched | `RESTART 1` closes window 11 as crash, no settling, finalizes, `RUN COMPLETE`; status `topup_cut: true` |
| S, slow run | windows 1, 2, 4, 5, 6 at 3.0x | `STOP: 3 of 6 ... excluded with certainty`; `p03c_fit.py` refuses the stopped run |
| N, noise alone | windows 2, 3, 5, 7 at 1.45x with per-fit noise 0.35; certainty count raised to 200 | window 0 excluded, not counted toward the stop; run completes |

The mutation controls on A and B: V1 with the inverted table fails, and the slope check fails
with each tested class unadjusted.

## 10. Attempt 1-3 data

- **Not reused in any fit or gate.** Each attempt is another session (attempt 1 at 1.22-1.37x
  attempt 3), each holds block 1 only, and the gate statement covers one attempt. Pooling
  them would also make the sealed files of three sessions gate one model.
- **Attempt 3 cannot be resumed.** Its stop is terminal and its restart gap has passed. Under
  rev 7 none of its windows would have been excluded within either connected group, and its
  sentinel sets put both groups at the same level; the grid alone cannot show the latter.
- **Their sealed files stay hashed and unopened.**
- **Used here, and legitimately:** grid, sentinel and progress records, for the diagnosis and
  for section 6. They chose the design, not any coefficient. Attempt 4 is a fresh run from the
  same `queue.json` on `claude/x138-calibrate-f`, archived if it stops as `p02c-attempt-4/`
  (brief `brief-calibrate-f.md`).

## 11. Declared numbers (new in rev 7)

| number | value | where |
| --- | --- | --- |
| repeat fits per (window, member) for a state; pooled fallback | 20; 20 | 2 |
| pooled repeat fits for a certain exclusion; or beyond the band by | 60; 1 se | 3.3 |
| V1 stratum size; rms; largest | 20; 0.03; log 1.10 | 2 |
| slope diagnostic group size; tolerance; size classes (reported, gates nothing) | 50; log 1.03; 1 s and 10 s | 2 |
| filler target per member; filler cell estimate | 20; 2.0 s | 3.4 |
| top-up reserve in the projection | 0.5 h | 3.8 |
| retained measurements: light and sealed-file cell; heavy cell | 2; 1 | 3.7 |
| Huber cut; sweeps; reweight | 1.5; 200; 10 | 2 |

## 12. The laptop run (rev 7.2)

Eric chose on 12-12 to run attempt 4 on the laptop (eudaimonia, the local queue) instead of a
fourth cloud VM. The design (sections 2-4, 11), the queue, every seed, band, gate and stop rule
are unchanged. What changes is the machine and how the harness reads it.

**The calibration machine is the laptop.** `machine-eudaimonia.json` (p02b laptop arm, on branch
`claude/x138-laptop-threads`, `rows/X138/probes/p02b-records/`) records
Windows 11, an Intel family 6 model 186 processor (a hybrid part), 10 physical cores and 16
logical processors. Prices therefore state the laptop's speed. Other machines stay with
`SPREAD = 3.0`, as before; the `_cost.py` docstring names the laptop as the calibration machine.

**It runs on Windows directly, not under WSL2 or Docker.** The harness read Linux `/proc`, so
rev 7.2 adds a Windows path (psutil, the Windows processor topology call), chosen over a Linux
VM for two reasons. A VM's virtual CPUs are scheduled by Windows across performance and
efficiency cores, which a process inside the VM can neither see nor stop; and inside a VM,
`/proc/stat` shows only the VM, so the other-CPU rule (5% of one CPU) would miss every Windows
process. Natively, both are under the harness's control:

- **Pinning.** The parent and every worker are pinned to one logical processor on each of four
  performance cores (`cpu_plan()`). The performance cores are those of the highest efficiency
  class; the first one is left to the system, which favours it for interrupts and deferred
  calls, and the next four are used. Like the 4-vCPU VMs of attempts 1-3, the run has four
  processors, so the thread triples (1, 2, 4 threads) fit; unlike them (whose vCPUs were likely
  hyperthread pairs), the four are separate physical cores with their siblings idle, and
  efficiency cores never run a fit. Workers pin themselves before importing any library, so
  BLAS and OpenMP threads inherit the mask. A
  machine with fewer than five performance cores refuses to start.
- **Other-process CPU** is read over the **watch set**, all logical processors of the four run
  cores (their hyperthread siblings included, since a sibling's load slows the core), from
  per-processor busy time (user plus kernel less idle). The worker and the parent are pinned
  inside it, so the 3.1 subtraction is exact. Load on the other cores is not counted: it does
  not share the run cores. The 0.05 CPU limit is unchanged.
- **Restart checks.** The boot id is the kernel's boot counter (`BootId` under the registry's
  `PrefetchParameters` key), which increases once per boot; the derived boot time was not used
  because a clock-sync step can move it (review 12). The hardware record adds the
  run cores and watch set; a restart whose core plan differs from the launch's stops, like a
  changed `nproc` or CPU model (3.9).
- **Diagnostics.** Windows has no `getrusage` or load average: user and system CPU come from
  psutil, page faults are all faults (Windows does not split minor ones), and `loadavg` is null.
  None of these feeds a price or a gate.
- **Files** are written with LF line endings, and `.gitattributes` marks the record folders
  `-text`, so `sealed.sha256` matches the committed bytes on any checkout.

**Clock resolution.** Windows charges process CPU time in scheduler ticks of about 15.6 ms (the
p02b laptop records are multiples of 1/64 s). A timed fit lasts at least 0.5 s of wall (rev 6.4
repeats short fits), so the quantization error of one measurement has an sd of about 6.4 ms per
busy processor, about 1.3% at 0.5 s and 0.3% at 2 s, for a thread that is busy throughout. A
multi-thread fit whose pool threads wake and sleep in step with the timer can be charged with a
small bias rather than noise (review 12); this is a residual risk for the 2- and 4-thread cells,
listed below, not a measured effect. `short_fit_s` stays 0.5 s (raising it would change what a
measurement means relative to attempts 1-3's design). The pre-flight records the clock's step.
Sentinel fits are single fits of 1 s or more of CPU. V1's 0.03 rms already holds this noise if it
passes; if it fails, the run stops before unsealing (3.5), so the gate does not weaken.

**Pace.** At one thread, the p02b laptop arm's steady repeat (repeat 1, unpinned, Windows
scheduling) against the cloud VM's p02b threads records on the same 16 cells gives a median
laptop/VM ratio of 1.07 (range 0.75-1.74), inside section 7's 0.86-1.19x. The projection rule is
unchanged: above 18 h after trims the run stops after block 1. Pinning to performance cores can
only make the pace steadier.

**Pre-flight (`idle`, then a dry smoke).** Before launch, with nothing else running,
`p02c_calibrate.py idle` prints the core plan and the clock step and reads other-process CPU
over the watch set once a minute for 15 minutes (with interrupt plus DPC time shown beside it).
It must pass (every minute at most 0.05 CPU). Then a dry queue in a temporary folder runs with
an injected crash and is relaunched; it must print `RESTART 1` and `RUN COMPLETE`. That
exercises worker spawn, pinning, process CPU, the boot id and the restart path on Windows before
the real attempt (review 12). Neither is part of the attempt; the dry folder is deleted.

**Machine conditions** (brief): mains power, lid open, Windows power mode "Best performance",
sleep, hibernate and lid-close action off, Windows Update paused, Automatic Maintenance and
scheduled Defender scans moved outside the run, power throttling off for the interpreter,
nothing else from the local queue running, and no interactive use. A Windows reboot is a new
boot under 3.9 (6 h gap, longer settling); after one, the queue session must be reopened and the
run relaunched within 6 h, which needs Eric if it happens unattended.

**Residual risks (review 12), disclosed, not gated.** (1) Turbo frequency depends on how many
cores are busy and on the laptop's power limits, so a 4-thread fit may run at a lower clock than
a 1-thread fit; the VMs did not show this. Prices then state the laptop's frequency behaviour,
and the thread factors carry it; the window state absorbs only a shared drift, not a
thread-dependent one. (2) The tick-charging bias above for multi-thread cells. (3) Windows
background work (maintenance, Defender, indexing) that starts while the machine looks idle: the
brief disables what it can, and anything left is caught by the other-CPU rule and discards
windows (the 25% rule then stops the run rather than pricing noise). (4) Thermal state: a
sustained run may hold a lower clock than the short p02b arm; the window state tracks a slow
drift, and V1 and the raw-also rule judge what remains. None of these can pass a bad fit
through the gate: each either shows in the held-out cells or is a level shared by the laptop's
users of the prices, which the SPREAD bound covers for other machines.

**What is not changed.** The thread-check sets, holdouts, sealed list, hull, filler stream,
windows, bands, V1, the raw-also rule, the projection, the 20 h stop and the top-up cut. The
Linux path is byte-for-byte the rev 7.1 logic (a dry smoke run on Linux completed after the
change).

## Response to review 10

| finding | resolution |
| --- | --- |
| 1 (major) V2 cannot run at full-run sizes | Replaced by the slope check: both directions pooled per (member, size class), Huber slope, fail when `\|b - 1\| x max \|log S\|` > log 1.03 at 50+ fits, smaller groups reported (2). The draft's 1.05 and its evidence are not moved; V2 is gone. Mutation controls (inverted table for V1, unadjusted class for the slope check) and the power note are in the frozen file (2, 4.4). Section 6's size claim corrected. |
| 2 (major) early stop on noise | Only certain exclusions count: 60+ pooled repeat fits, or beyond the band by one se, with a per-group se (3.3). Exclusion and top-up use the plain band. Smoke case N: noise alone does not stop. |
| 3 (major) top-up cannot fix stubs | Every window, top-up windows included, is padded to 20 repeatable fits per member with filler from `x138-p02c-filler`; fillers feed the state model only (3.4). Sized from queue estimates before launch: 131 fits, about 0.03 h. |
| 4 attempt 3 counterfactual | 1.2, 6 and 10 reworded: the grid shows no exclusion within each connected group; the sets carry the cross-group claim. |
| 5 2-of-3 sealed rule | Named as a declared deviation from review 6 M2 (3.7); in-window spells kept, stated (3.2); `--final` prints each sealed cell's measurements (4.5). |
| 6 raw rule | Mandatory, defined as unadjusted sealed medians over retained windows against the same frozen predictions; pairs, thread checks and witnesses must pass both (2). |
| 7 wording | Gate statement keeps "on each untouched sealed design" and "one attempt (the calibration machine)" (header). `SPREAD` docstring line carries [min S, max S], spell share and `a(m)`; 3.0 covers 2.06 (2). |
| 8 coverage | The frozen file states which records V1 and the slope check cover (2, 4.4); section 8 lists what is adjusted by assumption. No shrinkage. |
| 9 `--final` refusal | Refuses only a sealed record in a retained window without a table entry; other windows' sealed records are ignored (4.5). |
| 10 budget and late failure | Top-up reserve 0.5 h in the projection (3.8); the 20 h crossing at 1.20x is stated (7); V1 at the end of block 2 (3.5). |
| 11 restart reference | Kept, with the reason (3.9). |
| 12 counters | `set_flag` added to the rev 6.4 `window_close` line; requeue and records for other-CPU discards unchanged; the stop counts `discarded`, not `crash` or not-estimable (3.1, 3.3, 3.11). |

## Response to review 11

| finding | resolution |
| --- | --- |
| Slope check cannot gate (regression dilution; 14 of 20 null runs fail) | Reported only: `valid` in `p03c_fit.py` is V1 alone, and `--final` checks V1 alone (2, 4.1, 4.4, 8, 11). The check, its groups, mutations and power note stay in the frozen file. V1 and the raw-also rule are unchanged. |
| Section 7 hours at 1.20x | Corrected: 18.1 h projected, the run stops at the projection about 6.6 h in; break-even about 1.19x; at most about 18.5 h without a reboot (7). |
| Recommended: hard stop inside the top-up | Done: `topup_cut` cuts block 4 and finalizes; a restart after it only finalizes (3.6; smoke cases T and T2). |
| Queue label | Fixed before this revision (60c9da08). |

## Response to review 12 (rev 7.2 laptop adaptation, Opus)

Verdict: ready after fixes. All findings taken.

| id | finding | change |
| --- | --- | --- |
| F1 | Windows path untested before a 20 h run | brief: dry smoke with an injected crash and relaunch (`RESTART 1`, `RUN COMPLETE`) before launch; section 12 |
| F2 | boot time from psutil can move with clock sync | boot id is the kernel `BootId` counter (registry); no fallback, a failed read refuses to start |
| F3 | no way given to wait in the foreground | brief: 540 s foreground sleeps, check every 4th, checkpoint every 6th, never end the turn |
| F4 | a reboot kills the session | brief and section 12: the queue session must be reopened within 6 h; the coordinator tells Eric at once |
| F5 | tick charging may bias multi-thread cells | section 12 clock paragraph restated; listed as a residual risk |
| F6 | Turbo depends on active cores; VM vCPUs were likely hyperthread pairs | section 12 pinning text corrected; residual risk listed |
| F7 | maintenance, Defender, power throttling | brief disables Automatic Maintenance, runs Defender before launch, turns power throttling off for the interpreter; risk listed |
| F8 | `Start-Process` child of the session | launch through WMI `Win32_Process.Create`; survival checked in the next call; pid file holds the wrapper |
| F9 | relaunch variables incomplete; orphan workers | brief lists every variable; leftover worker is reported, not killed |
| F10 | lid close sleeps the laptop | lid open, `LIDACTION` 0 |
| F11 | "section 13" references | corrected to 12 |
| F12 | machine file location | branch and folder named |
| F13 | interrupt/DPC accounting unverified | `idle` prints interrupt+DPC over the watch set beside other-CPU |

The dry crash-and-relaunch smoke in the brief ran clean on Linux after these changes.
