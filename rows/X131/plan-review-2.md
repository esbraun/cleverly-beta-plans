# X131 Part A plan review 2 (rev 2)

**Verdict: amend then implement.**

Read: plans commit `5776402` (`rows/X131/plan.md` rev 2), code at cleverly-tmle `86ae852d`. This is
a repeat review (guide/process.md, "Repeating a review"). It covers the rev 1 review's findings, its
remediation table, and `git diff 3af35e8 5776402 -- rows/X131/plan.md`. Sections the diff did not
touch were not re-reviewed. Reviewer: adversarial statistician and code review, 2026-12-02.

Counts: **0 blocker, 1 major, 6 minor, 3 nit.**

The major (R1) is in the verdict scope, which section 1 item 6 and section 5 "Registration" define.
It must be settled before the declaration. It does not touch storage, `_pit.py`, the witnesses or
the cells, so implementation of those can start.

Scratch scripts are in `/tmp/claude-0/x131-review2/` and were run with
`/home/user/cleverly-tmle/.venv/bin/python`:
- `fw.py`: family-wise pass probability;
- `cw.py`: rev 2 CW law strength, using the rev 1 review's `power.py` helpers.

## Previous findings

| finding | resolved | note |
| --- | --- | --- |
| M1 omitted interaction undetectable | resolved | INT and INTc are declared readings. Detection is gated on NPH and CW. The 2.5 caveat names the blind spot, and Q5 records the decision card. The handling is sound. One claim about the alternative answer is too narrow (R6). |
| M2 vacuous or unbounded scope | **not resolved** | Two parts are fixed: the single F3 threshold (0.055) and `bins = 10` (passed=None otherwise). The axes it names do not do what the plan uses them for: `event_share` is a different quantity, `coarsened = True` cannot be contained, and the PIT reading has no configuration reader (R1). |
| M3 out-of-fold witness cannot fail | resolved | The new witness changes fold-mates' outcomes and row i's own status with a frozen plan, and it can fail. It checks one new array and one old one (R4). |
| M4 before/through and cut witnesses | resolved | Mutations (f) and (g) are added, the law has atoms at the cut, and the record witness on lattice-tied times asserts the strict `>`. Each can fail (check 4). |
| M5 oracle size | resolved | Cells O1-O3 measure the size of the Wald and merge on the true curves. 2.2 now states the projection result. Interface detail in R3. |
| m1 merge wording, selection | resolved | |
| m2 censored share, Ch, D-size rule | resolved | Ch is defined by event share, and the D-size reading rule is declared. The event-share definition conflicts with the scope axis (R1). |
| m3 combined warning rate | resolved | |
| m4 missing files and answers | resolved | The refusal codes are mostly right. `IMPLEMENTATION_GAP` lacks its alternative, and `horizon=` has a type gap (R5). |
| m5 Austin attribution | resolved | |
| m6 docs list | resolved | |
| m7 time-t weights, tied deciles | resolved | |
| m8 pilot scripts | resolved | `rows/X131/wald_{pilot,tol,counts,merge}.py` are at `5776402`. |
| N1-N4 | resolved | |

## Findings

### R1 (major). The `CalibrationScope` axes in section 1 item 6 do not mean what the plan uses them for, and the reading has no configuration to match

Evidence.

- **`event_share` is a different quantity.** Plan `:89-92`, `:378-379` and Q4 `:530-531` define the
  event share as "events before the cut over `n`". They use it to bound censoring burden, which was
  M2's aim. The axis's value comes from `continuous_survival_configuration`, defined as follows:
  - `FitConfiguration.event_share` is "the share of the observed events, of any cause, at or before
    the estimand's time" (`validation/_interpretation.py:176-178`);
  - it is computed as `float(np.mean(observed <= time))` with `observed = T[D > 0]`
    (`:622-624`).

  Its denominator is the event count, not `n`, so it does not bound the censored share at all. A
  fit with 95% censoring and every event before the horizon has `event_share = 1`. With the cut at
  `t80`, laws C and Ch can sit close together on this axis even though their burdens differ by a
  factor of two. The heavy-censoring cap that M2 asked for, and that Q4 relies on, is therefore
  absent.
- **The reading has no configuration reader.** The configuration is read per estimand:
  `fit_configuration(result, estimand)` dispatches to `continuous_survival_configuration(result,
  estimand)` (`:300-322`, `:560-626`). That function needs an estimand name for `estimand_kind`,
  `inference`, `min_event_count` and `event_share`. A censored PIT reading belongs to a curve, not
  an estimand, and the plan does not say which configuration the verdict lookup reads. The study's
  oracle cells (O1-O3) have no fit at all. Yet item 6 sets `event_share_range` from "the gated F
  and O cells", and `_share_axis_problems` (`:2679-2687`) requires every passing size cell to
  record event shares.
- **`coarsened = True` cannot be contained.** `continuous_survival_configuration` never sets
  `coarsened`, and the field docstring says so: "A continuous-time survival fit leaves it `False`:
  censoring is part of that family's every law" (`:206-211`). `check_scope_containment` then
  reports "covers missing or censored data, which no passing size cell ran" (`:2606-2610`). The
  X101 continuous-survival rows set `coarsened=False` (`:1499`).
- **The named axes are not enough for the containment check.** `check_scope_containment`
  (`:2542-2648`) and `_share_axis_problems` also require these axes to be restricted:
  - `methods`, `estimand_kinds`, `outcome_families`, `treatment_kinds`, `inference`,
    `known_mechanism`, `arms`, `replicates`, `nodes`;
  - `covariates_per_row_max` and `variances`;
  - `in_sample_adaptive=False`. The default `True` fails the check unless some passing cell ran an
    in-sample adaptive fit.

  The containment check also forces the values of two axes the plan names:
  - `cross_fitting`: the values are strings `"folds=K"`. So "cross-fitted only" becomes
    `frozenset({"folds=10"})`, and a 5-fold fit is out of scope.
  - `n_min`: it is bounded by the smallest passing cell's `n` for *each* kind, power included.
- **`bins = 10` and `m` are not axes.** `CalibrationScope` has no such fields (`:705-730`). They are
  enforced by item 3's `passed=None` rule and by the module constant, which is fine. Item 6's
  "plus `bins = 10` and the module constant `m`" reads as if they were axes.

Remediation.
1. Define a configuration reader for a censored PIT reading, for example
   `censored_pit_configuration(result, curve)`. Name the value of each axis it records, including
   the estimand kind (a fixed tag such as `"continuous:censored_pit"`), the inference status (a
   fixed tag) and the cause count.
2. Choose the burden axis explicitly. The rule should bound the share of rows with an observed
   event of the run (any-cause events for the survival rule, censorings for the censoring rule)
   before the cut, over `n`. Either:
   - add a new axis with that meaning to `CalibrationScope`, with its `mismatches`,
     `plain_mismatches` and containment entries; or
   - fill `event_share` with it in the new reader and document that it then means something else
     for this instrument.

   Do not reuse the estimator rows' definition. State which run's share each rule reads.
3. Set `coarsened=False`, as the X101 rows do, and give a full `CalibrationScope` literal in
   section 5 "Registration" that `check_scope_containment` accepts. For the O cells, either:
   - leave them out of the rows' `study` tuple, as study-level gates only, and say so; or
   - give them a recorded configuration and event shares built from the drawn data.
4. Write "ten-fold cross-fitted fits" in item 6 and the docs, not "cross-fitted fits".

### R2 (minor). The family-wise numbers are right; the P0 decision covers only Ch, and its own resolution is coarse

Evidence. `fw.py` treats the cells as independent, with each run of a cell as its own gate:

```
size 0.05: one gate 0.99991  twelve 0.9989
size 0.055: one gate 0.99313  twelve 0.9206
size 0.06: one gate 0.89654  twelve 0.2697
power 0.8: one 0.967090 four 0.8747     power 0.85: one 1.000000
M1 at 0.97, R500, lower>=0.90: 0.9999993
family 0.05: 0.9989  0.055: 0.9206  0.055 with D3,D6 at power 0.80: 0.8610
```

- The plan's 0.999 and 0.92 are confirmed (twelve size gates, four power gates, and M1 counted as
  two gates near 1). Within a cell, the two runs are positively dependent, so these are lower
  bounds.
- The family-wise probability falls steeply between 0.055 and 0.06. The plan's own true-curve
  pilot (2.3 table) read merged rates of 0.058, 0.074 and 0.070 on toy laws. Only Ch has a P0
  escape (`:419`, Q4). If the oracle rate on C or Cc is near 0.06, the study is likely to go red
  with no pre-declared alternative.
- P0's 2,000 oracle draws give a standard error of about 0.005. A true rate of 0.06 then reads at
  or below 0.055 about 15% of the time, so the F3 decision is noisy.

Remediation.
- Oracle draws cost seconds, so give P0 at least 20,000 oracle draws per law (standard error about
  0.0015).
- Have P0 report the oracle rate on C and Cc too, and declare now what happens if either exceeds
  0.055. The existing red-cell rule is one acceptable answer, but say so.
- State that the 0.92 assumes power of at least 0.85 on D3 and D6 (see R7).

### R3 (minor). The oracle cells measure what M5 asked, but the entry point they share with the engine is underspecified

Evidence.
- O1-O3 (`:408-411`, table `:420`) read the true `S` and `G` on each draw's grid and cut through
  `_pit.censored_pit`. That isolates the Wald and merge from estimation error, which is what M5
  asked. The gate "as F1 (O3 as F3)" is sound, and the red-cell rule covers an O failure ("a size
  row above its gate").
- Section 3 (`:295`) gives the signature `censored_pit(record, curve, bins, m)`, but says that it
  reads "the result's data `time` and `event`", which are not on the record. An oracle with no fit
  would therefore have to build a `ContinuousSurvivalRecord`, or a stand-in, to reach that path.
  The plan does not say which. A stand-in that skips the record-reading lines leaves the past-cut
  selection (`grid_end`, through or before) outside the oracle's coverage.

Remediation. Give `_pit` an array-level entry point, for example `pit_reading(before, through, time,
status, grid_end, bins, m)`, holding everything from the past-cut selection onward. Make both the
record path and the oracle call it, and fix the signature in section 3 to take the data.

### R4 (minor). The out-of-fold witness checks one new array and one old one

Evidence. Section 4 item 2 (`:337-342`) asserts bit-identity for `survival_before_time` and
`retention_at_time`. `retention_at_time` is existing code. The new arrays `survival_through_time`
and `retention_through_time` get only the recomputation check, which is held out only if the
reference `hazards.*` is. Changing fold-mates' times can also move `u_M` if one of them holds the
largest observed time at or below `last`, which would change a past-cut row's `τ` legitimately.

The witness can fail on a leak. Fold-mates' outcomes and row i's own status enter only the other
folds' models. The grid is global, but a grid point inserted where a training Breslow curve is flat
adds an exact zero jump, so the products stay bit-identical.

Remediation. Assert bit-identity for all four arrays. Choose row i with `T̃_i < u_M`, and leave the
row holding `u_M` unchanged.

### R5 (minor). The refusals: `IMPLEMENTATION_GAP` needs an alternative; `horizon=` is typed `int`

Evidence.
- `Refusal.__post_init__` raises `TypeError` for any code other than `INVALID_DECLARATION` that has
  no `alternative` (`src/cleverly/_refusal.py:97-100`). The plan's `IMPLEMENTATION_GAP` refusal
  (`:64`, `:473`) names roadmap X131 but no alternative. Other gaps pass `NO_ALTERNATIVE`
  (`survival/cox.py:42`). X131 is not yet in `docs/roadmap.md` (grep finds nothing); section 7
  adds it, so that part is fine.
- The `INVALID_DECLARATION` uses are right. A point fit holds no fitted survival curve, and
  `regimen=` on a fit with no regimens matches the code's meaning: "cannot run on the declared
  sample or design".
- `calibration(..., horizon: int | None, cause: str | None)` (`plotting/_diagnostics.py:358-364`)
  takes a time-point index from the longitudinal path. Section 1 item 4 (`:75`) draws the table "at
  that target time", which on a continuous fit is a float.

Remediation.
- Pass `alternative=NO_ALTERNATIVE` (or name a call, if one answers the question) on the
  `IMPLEMENTATION_GAP` refusal.
- State whether `horizon=` is an index into `result.horizons` or a time value, and test a value
  that is not a target time (refuse, `INVALID_DECLARATION`).

### R6 (minor). Q5's "a different answer changes only D2/D5 rows and budget" is too narrow

Evidence. Detection on INT needs about `n = 15,000` (rev 1 review). If D2 and D5 become gated power
cells at that `n` and are named in the survival rule's `study` tuple, `check_scope_containment`
checks `n_min` against the smallest passing power cell's `n` (`_interpretation.py:2623-2625`). That
forces `n_min = 15,000` for that rule. The other way out is to leave them unnamed, and then they
license nothing.

Remediation. In Q5 (`:532-535`), name what the other answer would change: the cell's `n`, the
budget (about 1,000 fits at 7.5 times the rows each), and whether those cells enter the row's
`study` tuple.

### R7 (minor). The CW strength plan cites a number from the dropped law; the window is narrow and the design-test estimate is noisy

Evidence. Plan `:401-403` cites "the `L2` shape term alone in censoring λ ≈ 7" and says CW's
switch is "strengthened" from there. That λ is for the rev 1 shape term (`kc = K·e^{0.3 L2}`). The
rev 2 law is a sign switch of the `L2` coefficient at the censoring median (`:394-396`). `cw.py`
uses the same method (limit fit on 30,000 rows, read on 60,000, `n = 2000`, B = 10). Here `b` is
the size of the `L2` censoring coefficient, so `±b` means it runs at `+b` before the censoring
median and `−b` after it:

```
b=0.4  censoring nc=0.2, 0.2      power 0.055    (the law as written, +0.4 -> -0.4)
b=0.6  nc=2.1, 2.5                power 0.13-0.15
b=0.9  nc=9.4 to 17.2 (6 reps)    power 0.53-0.84
b=1.0  nc=15.7 to 22.2 (4 reps)   power 0.80-0.94
b=1.1  nc=18.9 to 27.5 (4 reps)   power 0.88-0.98
b=1.2  nc=33.6, 30.4              power 0.99   (Cox ConvergenceWarning on the 30,000-row fit)
```

The target is reachable, at `|b|` of about 1.1 to 1.2. The law as written has no power. One
λ̂ has a spread of about ±4 at λ ≈ 20, so a single design-test draw that reads 0.9 can be a true
0.8. That lowers the family-wise probability to about 0.86 (R2).

Remediation.
- Delete the λ ≈ 7 sentence and state the switch magnitude.
- Have the design test take the median of at least four independent limit-fit and test-sample
  pairs on a pinned seed, and target power of at least 0.95, which needs λ ≥ about 20 at df 9, so
  that a true power of 0.85 is cleared with margin.
- P0's 200 confirmation fits then check it (standard error about 0.02).

### N5 (nit). 2.5 still reads "`[0, u_M]`, the last target time or restricted horizon"

2.1 now distinguishes `u_M` (the largest observed time at or below `last`) from `last`, and says
that the reading tests `[0, last]`. Line `:278` should say `[0, last]`, with `u_M` reported.

### N6 (nit). The "fewer than two merged groups" condition is not equivalent to "fewer than 2m events"

Groups close only at bin boundaries. If at least `2m` events fall in one bin and none above it, the
walk yields one group and a short top group that merges down, so there is one group despite at
least `2m` events. Define the withheld case by the group count (`:118`), with the event count as
its usual cause.

### N7 (nit). Serialization witness and `grid_end`

Section 4 item 6 says "a round trip keeps the arrays". `grid_end` is a float field. Name it, so
the round trip pins the value the past-cut rule reads.

## Checks

1. **Oracle cells O1-O3.** They measure the size of the Wald and merge on true curves, through the
   shipped module. They have their own seed streams and are gated as F1. The interface gap is in
   R3, and how they enter the scope rows is in R1.
2. **Family-wise probability.** Recomputed: 0.9989 at size 0.05 and 0.9206 at 0.055. They match.
   Sensitivity is in R2 and R7.
3. **CalibrationScope axes.** `causes` (count of event types, `len(result.causes)`) and `n_min`
   mean what the plan uses them for. `event_share_range` and `coarsened` do not. `cross_fitting`
   must name `folds=10`, and the reader is missing. See R1.
4. **New witnesses.**
   - Item 1's (f) and (g) can fail: with an atom of `C` (or `T`) at `u_M` and mass past the cut,
     reading `G(u_M^-)` (or `S(u_M^-)`) changes the upper end of every past-cut interval, so the
     spread mass in the bins below it moves.
   - Item 2's strict `before > through` on lattice-tied times fails on an index swap. The
     censoring analogue fails if `retention_through_time` is read at `own`.
   - Item 2's out-of-fold witness can fail on a leak (R4).
5. **Past-cut rule and `grid_end`.** Correct.
   - `through = min(searchsorted(grid, T, "right") − 1, M − 1)` reads `u_M` for `T > u_M`. `own`
     (`engine.py:1546`) reads `u_M^-` there, which the plan now excludes.
   - `grid = np.unique(T[last >= T])` (`:1398`), so no observed time lies in `(u_M, last]`. A float
     `grid_end = grid[-1]` compares exactly with the data's `T`.
   - Event and censored rows at `u_M` read the right ends in both runs.
   - Serialization nit in N7.
6. **Refusals and codes.** See R5.
7. **CW strength.** See R7.
8. **Cross-section consistency.**
   - The budget is consistent (9,000 + 6,000 + 500 fits; D2 and D5 still run).
   - "Five record fields" is consistent.
   - Item 5 and section 5 agree on P(either rejects).
   - Q4 agrees with item 6.
   - New inconsistencies are N5 and R6.
9. **M1 handling.** Sound. D2 and D5 are pre-declared readings with an expected rejection of 0.1 to
   0.2. Their result supports the 2.5 caveat. The plan proceeds on the recommended option without
   an irreversible step. R6 corrects only Q5's claim of what the alternative would change.

## Remediation (plan rev 3)

| finding | adopted / rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| R1 | adopted | 1 item 6 (own configuration reader, new `observed_share` axis, `coarsened=False`); 3; 4 item 4; 5 registration (full scope literal; O cells study-level only); 7 | - |
| R2 | adopted | 5 P0 (20,000 oracle draws; C and Cc read; no declaration if C or Cc exceed 0.055), family-wise assumption stated | - |
| R3 | adopted | 3 (`pit_reading` array-level entry point shared by record path and oracle) | - |
| R4 | adopted | 4 item 2 (all four arrays; row below the cut; cut row unchanged) | - |
| R5 | adopted | 1 items 3, 4 (`NO_ALTERNATIVE`; `horizon=` is an index) | - |
| R6 | adopted | 9 Q5 | - |
| R7 | adopted | 5 laws (CW `b` = 1.1 start; λ ≥ 20 target; median of four pairs) | - |
| N5 | adopted | 2.5 | - |
| N6 | adopted | 1 withheld list | - |
| N7 | adopted | 4 item 6 | - |
