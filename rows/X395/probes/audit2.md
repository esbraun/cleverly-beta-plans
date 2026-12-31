# Registered replay at fcae02df

**No supported reversal found in the completed work.** Two studies complete,
one partial. The remaining 27 have timing fits only. No blanket clearance.

[Inventory](inventory2.csv) counts 841,000 matching package and property rows
in the 30 candidates. [inventory2.py](inventory2.py) follows registered directories
and streams both parquets, filtering primary rows by implementation and matching
RR names in estimands or property identifiers. Counts include controls and
multiple uses of one draw. The files lack the needed curve acceleration.
[verify2.py](verify2.py) checks continuous zero-based keys and cell counts in
the three largest studies against the committed tables and the refit checkpoints.

[refit.py](refit.py) calls the registered draw and fit routines, including the fit
seeds on the property ladders. It observes each distinct ratio estimate at
`ParameterEstimate._interval_limits` in memory, keeping the original answer.
The name filter is a probe for these known targets only. With positive reported
log spread, ordinary reference, independent rows and supplied inference, it tests
2|a|/s > 1. The paired baseline is the same refit. A false switch is an identity
on the full interval, test, coverage and downstream verdict inputs, regardless
of numerical drift since registration. No full study regeneration or re-judging
of untouched inputs. Checkpoints in refit*.jsonl record inclusive replicate
ranges, reads, eligible reads, peak score, switches and CPU seconds.

| Study | Matching rows | Keys refit | RR reads | Eligible | Peak | Switches | CPU-h |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| composite-tmle-targets | 374800 | 78800 | 144800 | 144800 | .29263 | 0 | 10.810 |
| missingness-tilt-inference | 100800 | 33600 | 100800 | 100800 | .72572 | 0 | 2.887 |
| riesz-point | 84400 | 7926 | 38030 | 31304 | 1.06010 | 4 | 5.902 |

- Composite includes both 2,000-key primary groups, seven 10,000-key calibration
  groups and three 1,600-key corrected groups (shard −11). Bias, untargeted
  and derived controls share samples. No change to a comparator or control.
- Tilt covers all three nonzero gammas on four 8,400-key scenarios including
  the 4,000-row ladder, weighted and cross-fit readers.
- Riesz covers 1,200 primary keys, all 3,200 ladder keys each at 500 and 1,000,
  and keys 0–325 at 2,000. The first two rungs have six and five distinct
  RR readings per key, respectively. Some labels reuse the same estimate.
  The both-wrong and invalid property groups have no RR.

## Changed readings

[moves.py](moves.py) pairs the [four switches](moves.txt) with committed points,
coverage and rejection. All four are experimental. Only the upper endpoint moved.
All four covered and rejected 1 before and after. The columns used by the judges,
including curve spread and bias, are identical. `verify2.py` reapplies the
`reported` and `union_bias` decisions in
`tests/studies/riesz_point_properties.py` with the registered
`evidence/property_verdicts.py:265` bias rule. The affected cells remain green.

| Cell | Replicate | Upper before → after | Registered coverage | Rejection |
| --- | --- | --- | ---: | ---: |
| D-Qwrong_rr_n500 | 555, 1156 | 2.23624 → 2.45308, 2.21264 → 2.62708 | .935 | .9634375 |
| D-both_rr_n500 | 1156 | 2.06340 → 2.37709 | .93625 | .94125 |
| D-both_rr_n1000 | 212 | 1.81696 → 1.89113 | .939375 | .999375 |

Carry these readings into Recorded before at implementation. No rerun triggered
by a checked switch. A partial ladder gives no verdict on unseen switches.

## Cost and work left

[Ledger by study](ledger.txt) lists all unfinished groups by study and estimated
remaining CPU-hours. Timed refits total 19.5988 CPU-h. The balance of the 20-hour
allowance covers imports, inventory, timing, restart and checks. At most three
single-thread workers. [timing.py](timing.py) priced one key per group
([keys, reads, CPU seconds and projected hours](timing.txt)). These are rough
estimates, particularly for iterative fits. [ledger.py](ledger.py) subtracts
completed keys before multiplying by the timed cost. Total remaining about
42.04 CPU-h, including 9.30 for Riesz (2,874 keys at 2,000 and 3,200 at 4,000),
21.89 for adaptive-iptw-repeats, 3.59 for adaptive-iptw and 2.42 for
case-control-known-prevalence. The other 24 are itemized in the ledger.
Timing keys are deliberately counted again in the remaining budgets.

The inventory includes E4, but the refit cost includes only E3 of
evalue-limit-coverage. The three parametric per-arm OAT property suites
(ids 20–22) build their own normal limits from estimates and SEs with
`control_row` and fixed `CRITICAL`, so only their primaries require replay.
Pointwise changes do not alter a simultaneous critical value. This audit
does not exhaust unnamed downstream uses outside the candidate list.
