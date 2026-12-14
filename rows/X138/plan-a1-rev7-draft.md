# X138 plan A1, revision 7 (draft): state-adjusted timing

Status: draft for review. It changes section 3.1 (windows, discard, requeue, stop rules), 3.5
and the header's gate statement of `plan-a1-rev6.md` rev 6.4. Everything else in rev 6.4
stands. No harness or fit script has been changed. No `sealed.jsonl` was opened: this draft
reads only `grid.jsonl`, `sentinels.jsonl` and `progress.jsonl` of attempts 1-3
(`claude/x138-calibrate-c`, `-d`, `-e`) and `queue.json`. The scratch scripts were in `/tmp`
and are deleted; section 6 gives the method so the numbers can be recomputed.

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
2. **The windows themselves were not slow.** Window states from repeated grid cells (section 6
   gives the model): windows 5-8 were at 0.975, 0.963, 1.019 and 1.043 of their mean. Windows
   0-4, tied together through the cells they share with attempts 1 and 2, span 0.975-1.005.
   So the rule discarded three windows whose state was within 4% of the rest.
3. **What did change after 5.3 h is the rate of short spells.** Share of repeat fits more than
   15% above their cell median, in 5-minute bins: 0-9% from 4.0 to 5.3 h (mostly 0, one bin at 9%), then
   10-20% in six of the eight bins from 5.3 to 6.0 h. The window medians moved by only +2% to
   +4%. In
   the burn-in 0.4% of sentinel fits were above 1.15 and no set of 126 would have failed; in
   the nine window sets 11 of 81 fits were.
4. **Two sets cannot measure a window.** A set's reading has a log-sd of 0.033-0.057 per member
   in the burn-ins of attempts 2 and 3 (0.015-0.021 in attempt 1, which the band's false-fail
   rate assumed). Window states vary with an sd of 0.03-0.05. The index "mean of the opening
   and closing set" correlates with the grid's window state at 0.31 in attempt 1 and -0.02 in
   attempt 3's windows 5-8. Sets do track large shifts: across the three attempts (states 30%
   apart) the correlation is 0.95 with slope 0.82.
5. **Real state does move, by steps of 5-8%.** Attempt 1: window states 0.930-1.053 of the
   median (the "12-16% slow phase" of rev 6.3 is this 12% range). Attempt 2: the closing set of
   window 3 read 0.92, 0.91, 0.89 with all nine fits consistent, and the next window's 34 grid
   fits ran at 0.945 against 1.02 before: a real step of about -7%, correctly seen, and it
   sat on the 1/1.10 edge. Relative to its own first window, attempt 1's windows 3-5 are at
   1.11-1.12.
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
instead of discarding on two set readings.

- **State model.** On `grid.jsonl` only, single-thread records only, cells with records in two
  or more windows: `log cpu = theta_cell + sigma_(window, member) + error`, fitted by
  alternating weighted means with Huber weights (cut 1.5 robust sd, scale 1.4826 x MAD,
  reweighted every 10 sweeps, 200 sweeps). Short spells fall in the Huber tail.
- **State.** `S(w, m) = exp(sigma(w, m) - median over windows of sigma(., m))`. The anchor is
  the attempt's median window, per member.
- **Estimable.** A (window, member) needs 20 or more repeat fits. With fewer, the member takes
  the window's pooled effect (the same model with one effect per window) if the window has 20
  or more repeat fits in all. Otherwise the window is not estimable.
- **Band, numbers unchanged.** A window is excluded when the median over members of `S(w, m)`
  is outside [1/1.10, 1.10], or any `S(w, m)` is outside [1/1.20, 1.20].
- **Adjustment.** Every retained record, in the grid, the triples at every k and the sealed
  file, has its CPU and wall time divided by `S(w, m)` of its window and member. A cell's value
  is the median of its adjusted measurements.
- **Sealed fits are adjusted the same way.** The state table comes from grid records only and
  is frozen, with a hash, before `--final`. Sealed and grid fits share windows, so both sides
  of the gate are stated at the same state. Leaving sealed fits unadjusted would compare
  prices at the median state with measurements at each window's own state.
- **Validity checks, on grid records only, before the freeze.** Split the repeated cells in
  two by the parity of the first byte of SHA-256 of the cell key. Estimate states on one half,
  adjust the other, centre each held-out cell on its own mean; do both directions.
  - **V1.** Over (window, member) strata with 20 or more held-out fits, the medians of the
    held-out residuals have an rms of at most 0.03, and none is outside [1/1.10, 1.10].
  - **V2.** For each member and size class (cell median CPU under 1 s, 1-10 s, over 10 s)
    with 100 or more held-out fits in each third: the median held-out residual in the slowest
    third of windows minus that in the fastest third is within log 1.05. This tests that one
    factor per member serves small and large fits.
  - **If either fails:** no freeze, no `--final`, nothing fitted. The attempt is reported as
    not adjustable. The raw medians are not used as a fallback.
- **Raw values cannot be rescued by the adjustment.** `--final` computes the gate on adjusted
  values, which decide, and prints the same ratios on raw medians. A pair that passes adjusted
  and fails raw ships unpriced. Recommended; the reviewer may drop it.

**What the numbers mean.**
- **The shipped price** is CPU seconds on the calibration VM at the median state of the
  attempt's retained windows. It is no longer "at the burn-in state".
- **The gate statement** becomes: every pair is within 1.5x of CPU seconds measured
  interleaved with the calibration fits, in the same windows, with both stated at the attempt's
  median state by a table fixed before unsealing.
- **The band keeps its width.** Rev 6.4 accepted states in a 21% span around the burn-in
  reference and let the spread inside it into the measurements. Rev 7 accepts the same span
  around the attempt's median and removes the spread inside it. The centre moves from a
  40-minute sample to the whole run. This is the one change of meaning, and it is why
  attempt 1 would have been retained (point 5 above).
- **`SPREAD`** is unchanged. Its docstring line gains the measured facts: within the attempt
  the state ranged over [min S, max S] and short spells of 1.2-1.75x occurred; between
  sessions on the same VM type states differed by 1.22-1.37x by member. The price is at the
  median state, so a user's fit in a slow spell reads above it.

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

## 3. Harness rules (`p02c_calibrate.py`, new `p02c_state.py`)

1. **`p02c_state.py`** holds the state model, the band test and V1/V2. The harness and
   `p03c_fit.py` both import it. It reads `grid.jsonl` and `progress.jsonl` and never opens
   `sealed.jsonl`.
2. **Sets.** Burn-in, reference, fresh-worker boundary sets and restart settling are
   unchanged. `close_window` records the set rule's verdict as `set_flag` and no longer
   discards on it. Status is `pass`, `discarded` (other-process CPU above 5%, unchanged, with
   requeue) or `crash` (unchanged).
3. **State check.** At each window close in blocks 2 and 3 and in the top-up, the parent fits
   the state model. From 8 estimable windows on, it stops the attempt when more than 25% of
   estimable windows are excluded or `discarded`. The 25% and the 8 are unchanged. In block 1
   no window is estimable yet, so the first check comes early in block 2.
4. **Top-up.** After block 3 the parent writes `state_exclude` lines for excluded and
   not-estimable windows and reruns their fits as block 4, in an order drawn from
   `x138-p02c-requeue` with parts ("topup", 1), under the same window and set protocol. One
   round. Then the state model is fitted a last time.
   - A sealed-file cell or light cell then needs 2 or more retained measurements; a heavy grid
     cell needs 1.
   - A grid cell without them is dropped and the hull check rerun (as after a trim, 3.4).
   - A sealed-file cell without them fails the attempt. No sealed design is ever dropped.
5. **All windows must form one connected set** through shared cells at the final fit, or the
   attempt fails. By design they do once block 2 has run.
6. **Restarts and reboots** are unchanged, including the settling comparison with the launch
   reference. A new host inside the band shows as a step in `S`, and is adjusted.
7. **Diagnostics only:** per fit, user and system CPU separately and minor page faults (from
   `resource.getrusage` in the worker), to tell kernel memory work from contention in a later
   reading. Per set, the three members' fit-level readings are already recorded.
8. **Smoke tests on the dry queue:** an injected 1.3x spell on one set changes nothing; an
   injected 1.15x window is excluded and topped up; injected 1.15x on 30% of windows stops; an
   injected 1.07x window is retained and its adjusted repeats agree with the others.

## 4. Fit rules (`p03c_fit.py`)

1. `cells_of` takes retained windows (status `pass`, no `state_exclude`) and the state table,
   and takes medians of adjusted CPU and wall. `n_iter`, prevalence and counts are untouched.
2. Thread triples: all three k of a triple are divided by the same `S(w, m)`; the state model
   itself uses k = 1 records only.
3. `p03c-frozen.json` adds: the state table, the per-member anchor, V1 and V2 with their
   strata, the excluded windows, the share of fits beyond 1.15x of their adjusted cell value
   per window, and the level `a(m)`: the median over boundary sets of reading over reference,
   which says where the attempt's median state sat against the burn-in. `a` is reported and
   gates nothing. The window-effect diagnostic of rev 6.3 (change 4) is replaced by this
   table; the boot effect is the step in `S` between boots.
4. `--final` checks the frozen hash, applies the frozen table to sealed records by window and
   member, and refuses a sealed record whose window has no entry. It prints adjusted and raw
   ratios (section 2).

## 5. Unchanged

- The 1.5x tolerance, the six pairs, every range, ladder, v0 and kappa rule, the witnesses and
  `SPREAD = 3.0`.
- The band numbers 1.10 and 1.20, the 25% stop from 8 windows, the 5% other-CPU rule, the 18 h
  projection, the trims, the 20 h stop, the restart limits and gaps.
- `queue.json`, `heavy.json`, all seeds, the designs, the sealed set and its handling
  (hash at the end, opened only by `--final`).
- The burn-in and its reference. They still decide when the machine has settled and whether a
  restart may resume.
- Sections 2, 3.2, 3.3, 3.6, 4 and 5 of rev 6.4, except that "passing windows" reads
  "retained windows" and measurements are adjusted.

## 6. Would it have worked: attempts 1-3

Method: all single-thread grid records of the three attempts, each (attempt, window) treated
as a window, the model of section 2 with member-specific effects. Block 1 ran in the same
order each time, so attempts are tied by shared cells; requeues tie windows inside attempts 1
and 3. Attempt 3's windows 5-8 share no cell with the rest and are fitted alone.

| | attempt 1 | attempt 2 | attempt 3 |
| --- | --- | --- | --- |
| windows discarded by the set rules | 6 of 8 | 1 of 4 | 3 of 9 |
| pooled state over the attempt's median | 0.930-1.053 | 0.945-1.027 | 0.975-1.005; windows 5-8: 0.963-1.043 |
| member states, min-max | 0.924-1.071 | 0.881-1.055 | 0.947-1.059 |
| windows excluded under rev 7 | 0 of 8 | 0 of 5 | 0 of 9 |

The 0.881 is boosting in attempt 2's last, crash-cut window on 8 fits; it would take the
pooled 0.945 under the 20-fit rule.

Held-out repeats (split by cell, both directions):

| data | state spread | stratum rms raw | stratum rms adjusted | pair log-difference, robust sd, raw to adjusted |
| --- | --- | --- | --- | --- |
| attempt 1 | 12% | 0.037-0.040 | 0.023-0.026 | 0.14 to 0.10-0.11 |
| attempt 3, windows 5-8 | 8% | 0.031-0.035 | 0.022-0.024 | 0.11 to 0.09-0.12 |
| attempts 1-3 as one run | 1.22-1.37x | 0.140-0.141 | 0.021-0.027 | 0.33-0.35 to 0.10-0.11 |

- Strata there have 8 or more held-out fits. At V1's 20 or more: rms 0.020 both ways, largest
  0.042, 37 strata. V1 passes.
- The last row is the hard case: two sessions 22-37% apart, a different factor per member,
  and adjusted repeats agree to the single-fit noise (0.06-0.08 per fit, so about 0.10 per
  pair). A scalar per (window, member) is enough well beyond the band.
- Size classes on that row: the slope of raw time on state is 0.81-1.12 in eight of nine
  (member, class) groups and 1.22-1.29 for lasso fits over 10 s. Inside a 1.10 band that
  leaves at most about 3%. V2's statistic on it is within 1.05 except lasso over 10 s at
  +0.051 (36 and 18 fits). Inside single attempts the groups are too small for V2 (10-25
  fits; values -0.074 to +0.004, which is split noise). So V2's threshold is not validated at
  its own sample size; a full run has several hundred fits per group.
- What this cannot show: a full three-block run, a top-up, or the adjustment of heavy cells,
  which have no repeats. No sealed record was used.

## 7. Budget, 4 vCPU

| part | hours |
| --- | --- |
| burn-in | 1.0 (up to 3) |
| three blocks, 14.08 h of queue estimate at 0.86-1.20x | 12.1-16.9 |
| top-up, 0-2 windows | 0-1.0 |
| requeue for other-CPU discards and state fits | under 0.1 |
| **total** | **13.1-18.9; about 13.5-14.5 at the pace of attempts 2 and 3 (0.86, 0.89)** |

Each VM reboot adds 1.2-2.5 h. The 18 h projection and the 20 h stop are unchanged; block 1's
wall time no longer contains reruns, so the projection is about 1.5 h lower than under rev
6.4 for the same machine. At attempt 1's pace (1.20x) the run still has almost no room, as
rev 6.4 section 6 says.

## 8. Risks

- **A wasted run is found later.** The state check first runs early in block 2, at about 6 h,
  where the set rule stopped at 5-6 h. A run can also fail V1 or V2 after 14 h.
- **The anchor is the run, not the burn-in.** A run that drifts steadily by up to 21% end to
  end is retained and adjusted. The gate is unaffected, because both sides share the table.
  The price's absolute level then carries that choice, which `a(m)` reports.
- **Heavy grid cells** are measured once and take their window's state from the light cells
  around them. A 20 s spell moves a 60 s fit by up to about 10% and a 500 s fit by about 1%;
  the median state does not see spells. Lasso fits over 10 s may respond about 1.25x as
  strongly as the member's factor.
- **Short spells stay in the data.** Light and sealed-file cells take a median of three, so
  one hit does not move them; two hits on one cell do. At a 10-20% hit rate that is 3-10% of
  cells in a noisy phase, each off by up to the spell's size. The frozen file reports the
  rate per window; it does not gate.
- **Thread triples** at k = 2 and 4 are adjusted by a state measured at k = 1. All three k of
  a triple run in one window, so the fitted difference keeps its relation, but a state that
  hits four busy threads harder than one is not modelled.
- **A reviewer may read the re-centred band as a loosening.** Section 2 states the argument;
  the alternative (burn-in anchor) is honest and would not have completed attempt 1.
- **Cause unknown.** Spells of 1.2-1.75x lasting seconds, clustered in phases, with wall over
  CPU at 1.00-1.01 and other-process CPU at 0.1-0.4%, fit contention from outside the VM
  (a shared core or memory bus). The new per-fit diagnostics may tell.

## 9. Attempt 1-3 data

- **Not reused in any fit or gate.** Each attempt is another session (attempt 1 at 1.22-1.37x
  attempt 3), each holds block 1 only, and the gate statement covers one attempt. Pooling
  them would also make the sealed files of three sessions gate one model.
- **Attempt 3 cannot be resumed.** Its stop is terminal and its restart gap has passed. Under
  rev 7 all nine of its windows would have been retained.
- **Their sealed files stay hashed and unopened.**
- **Used here, and legitimately:** grid, sentinel and progress records, for the diagnosis and
  for section 6. They chose the design, not any coefficient. Attempt 4 is a fresh run from the
  same `queue.json`, archived as `p02c-attempt-4/`.

## 10. For the reviewer to decide

1. The anchor: attempt median (proposed) or burn-in reference.
2. V1's 0.03 and V2's 1.05 and group size: new declared numbers, V2 not validated at size.
3. The "passes adjusted, fails raw ships unpriced" rule.
4. Whether one top-up round is enough, and the 2-of-3 rule for sealed-file cells.
