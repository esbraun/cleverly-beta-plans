# X138 plan A1, review 11: rev 7.0 and its harness

Reviewer: Opus, medium, independent of the implementation. Scope: `plan-a1-rev7.md` at 88cdeafd,
including its response to review 10, and `git diff 11cd9ca5 88cdeafd`: `p02c_state.py`,
`p02c_calibrate.py`, `p03c_fit.py` and `brief-calibrate-f.md`.

Data read: `queue.json` and `heavy.json`, and the `grid.jsonl` and `progress.jsonl` of attempts 1
and 3 (via `git show` from `claude/x138-calibrate-c` and `-e`). No `sealed.jsonl` was opened,
read or hashed, and the real calibration was not run. The scratch files were in
`/tmp/x138r11` and are deleted.

**Verdict: not ready.** One change is needed: the slope check must stop gating (finding 1).
Everything else is ready. One mechanical fix is already committed (60c9da08: the plan named the
queue's `plan` field as rev 6.3, but it is `plan-a1-rev6.md rev 6.2`).

## Method

I wrote a full-run simulator over the real `queue.json` (in `/tmp`, now deleted). It used:
- pace 0.89x, 30-minute windows, with the filler and the top-up as implemented;
- `p02c_state.py` itself, with the real configuration (`STATE_REAL` over the queue config);
- window states: common steps with sd 0.03 every three windows, clipped to ±0.09, plus member
  noise with sd 0.015;
- per-fit noise: sd 0.06, plus spells of +0.15 to +0.5 on 5% of fits.

The noise is calibrated against the real data. The simulated V1 rms is 0.020-0.021, against the
plan's real 0.020-0.024. The simulator also reproduces the plan's 24 windows and 131 filler fits.

## Findings

### Major

1. **Under the null, the slope check fails most good runs.** The failure comes after about
   15 h, and it refuses the freeze.
   - **Cause.** The regressor `x` is the held-out `log S`, which is estimated from the other half
     of the cells. Its estimation error is comparable to the true spread of states, so the OLS or
     Huber slope is attenuated towards 0 (errors in variables).
   - **Size of the error, real data.** The two half-estimates of `log S` correlate at only
     0.49-0.83 per member in attempt 3's windows 5-8, and at 0.89 in attempt 1. The slope
     check, run unchanged on those records, gives these slopes:
     - attempt 3: 0.60 and 0.76 for lasso, 0.83 for boosting, 0.46 for forest class 1;
     - attempt 1: 0.54 for forest class 1, with stat 0.0275 against 0.0296.

     A full run has more windows, so its `reach` (max |log S|) is larger, and the same slopes
     fail.
   - **Size of the error, simulation.** With a true slope of exactly 1, the check fails 14 of 20
     simulated full runs. The fitted slopes are typically 0.5-0.9.

     | variant | runs failed |
     | --- | --- |
     | wider steps | 3/8 |
     | no member effect | 6/8 |
     | per-fit sd 0.03, no spells | 0/8, but slopes down to 0.68 |

   - **Disattenuation does not save the check.** I tried an errors-in-variables-consistent
     estimator, `b = sum(y x_A) / sum(x_B x_A)`. It removes the bias, but it is too noisy at
     this tolerance: it fails 10 of 12 null runs, with |b - 1| up to 1.3. With 9 groups at a
     log 1.03 x reach tolerance, no slope estimator on these sizes can gate.
   - **Fix: the slope check gates nothing.** Keep it in the frozen file as a reported
     diagnostic, as the mutation outcomes already are. Report `b`, `reach`, the
     half-correlation and, optionally, the disattenuated slope. The plan's own argument covers
     this change: under the raw-also rule, every pair must also pass on unadjusted sealed
     medians, so a wrong slope cannot pass a pair. At most, it misstates the price level by the
     few per cent that review 10 bounded.
   - **What stays.** V1 stays a gate. It passed 20 of 20 null simulations, at rms 0.020-0.021
     against 0.03, and its inverted-table mutation failed in all 20. V1 is also what the block-2
     early stop runs.
   - **Edits.** Plan sections 2, 4.1, 4.4, 8 and 11. In code: `p03c_fit.py cmd_fit`, where
     `valid` becomes `validity["v1"]["pass"]` only, and `cmd_final`'s use of `state.valid`.
   - **The tests behind the old wording.** The response to review 10 says the check "can fail".
     It can, too easily. The dry smokes did not show this, because their injected spreads
     (1.25-3x) make the half-estimates reliable.

### Review 10 findings, checked in plan and code

| R10 | status |
| --- | --- |
| M1 slope check can fail | Yes, in code: `slope_check` fails tested groups, and `cmd_fit` refuses. It fails far too easily (finding 1 above). |
| M2 stop count | Resolved. `certain_exclusion` uses `stop_min_pooled` = 60 from `STATE_REAL` (merged by `run_config`), or 1 se beyond the band. The denominator is estimable plus `discarded`; crash and not-estimable windows are left out; the stop fires at 8+ and above 25%. Simulation: 0 stops in 20 null runs, and the largest counted fraction was 0.118. I ran the dry smoke case N with `stop_min_pooled` 60 (`--inject config`) through the real harness: it completes with no counted exclusion (window 5 is excluded, topped up and retained). |
| M3 filler | Resolved. The draws come from its own stream, `x138-p02c-filler` (window, member). Filler records carry `filler: true`. Fillers are excluded from `cells_of`, from the finalize measurement count, from `spell_share`, from the top-up ids and from requeues. The replay counts them without popping the queue. They enter only the state model and its checks. |
| m4-m12 | Resolved as tabulated in the plan. |

### Implementation

- **Connectivity.** `fit_state` uses the largest connected set of windows. The others are
  `disconnected` and not estimable, and each member falls back to its pooled state outside its
  own member component. During block 1 most windows are not estimable: only fillers and requeues
  link them. That is why the state stop can first fire in block 2.
  - Attempt 4 is connected by design. Every light cell recurs in blocks 2 and 3, and padding
    gives every window at least 20 repeatable fits per member. That covers heavy-dominated
    windows, tails and top-up windows.
  - If a window is still disconnected, `finalize` stops and `p03c` refuses. Connectivity may run
    through `state_exclude` windows. That is valid, because their records still identify the
    cell effects.
- **Adjustment.** The same frozen table, keyed by window, is applied by one function
  (`cells_of`) to the grid, to triples at every k and to the sealed file.
- **Freeze and gate.** The freeze happens before unsealing: `cmd_fit` reads only
  `sealed.sha256`, and `--final` checks the frozen hash and the table hash. The raw-also rule is
  applied to pairs, thread checks and witnesses.
- **Unchanged.** The restart and settling code is untouched apart from the replay of the new
  ledger lines. The projection adds the 0.5 h reserve, inside the trim loop as well.

### Implementer's questions

- **V1 mutation gates nothing.** That is right. If the states are flat, the inverted table
  equals the correct one, so the mutation cannot fail, and there is then nothing to adjust.
  Gating on it would refuse calm runs. Minor: add a power note when the mutation does not fail,
  as is done for the slope check.
- **The 60 threshold.** Tested as above: in the simulation and in the dry harness.
- **The 50-fit minimum.** The simulated full run gives 160-650 held-out fits per group; the
  smallest is boosting over 10 s at about 160-210. Every group reaches 50. A smaller group
  would only be reported.
- **20 h.** The 1.20x case is mis-stated in section 7. Trims save only 0.22 h of estimate, so at
  1.20x the projection is 1 + 16.9 + 0.5 - 0.26 = 18.1 h. The run then **stops at the
  projection**, at about 6.6 h, and does not run on to 20 h. The break-even pace is about 1.19x
  with a 1 h burn-in.
  - Below that pace, the clock reaches at most about 18.5 h without a reboot (projection plus
    the top-up beyond its reserve), so 20 h is crossed only with a reboot.
  - A hard stop leaves nothing usable.
  - Recommended, not blocking: when the hard stop would fire inside block 4, abandon the rest of
    the top-up and finalize. The excluded windows stay excluded, and the measurement rule then
    decides.
  - Also correct section 7's "13.1-18.9 h at 0.86-1.20x".
- **Queue label.** Fixed (60c9da08).

### Nothing widened

The 1.5x tolerance, the bands 1.10 and 1.20, `SPREAD`, `REAL_CONFIG`, `queue.json`, `heavy.json`
and the existing seeds are unchanged. The only new streams are `x138-p02c-filler` and the
dry-only `x138-p02c-smoke-noise`, and the top-up uses new parts on `x138-p02c-requeue`.

### Brief

The brief is mechanical and complete:
- attempt 4, on `claude/x138-calibrate-f`;
- `archive --attempt 4`, required;
- branches c, d and e are left alone;
- foreground polling with a 50-minute timeout, and hourly pushed checkpoints;
- the relaunch, stop and archive rules, with the new log lines explained.

Once finding 1 lands, remove nothing from it: the slope check is not a runner-side stop.
