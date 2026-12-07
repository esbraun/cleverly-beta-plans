# X151-F1 D2 declaration: the lead against declared alternatives, on library fits

Development study D2 of [the fix plan](../plan.md), rev 5.1, section 4 (step 4 of section 11).
Owner: X151. Status: declared and smoked, not run. Library: cleverly-tmle `7fec4e78` (D1's
commit), with no library change. Plans run commit: `9ac1fd41` (holds `d2.py`, `cells.py`,
`cells.json`, `family.py`, `rules.py`, `d2_select.py`, `truths.json`; recorded in
[brief.md](brief.md) as `RUN`), committed before the first D2 replicate. Runner brief: [brief.md](brief.md). Smoke record:
[smoke.md](smoke.md).

The rule is the plan's: section 4, rules 1 to 4 with readings (D-a) to (D-f), as `d2_select.py`
applies them. This file records what the plan leaves to the implementation. Where the plan text
and this file differ, the plan's text wins and the difference is a defect of this file.

## Question

Does the lead (plan section 3) pass rules 1 and 2 on fresh library fits, and does any declared
alternative of decision (b) (lead/W, F3) pass where Eric's answer makes it selectable? If no
selectable candidate passes, nothing is implemented and the D2 table returns to plan review; no
cell is rerun and no rule reread to change the outcome.

## What is fixed before the run

- **Cells** (61): `cells.py` (`python cells.py` prints them and writes `cells.json`). D1's 57
  with their laws and parameters unchanged, and `re+_equal100`, `ctk36_equal40`, `ctk12_equal40`
  and `iid_mix30`. R as plan section 4 "R": 4,000 on 25 calibration cells, 12,000 on
  `re+_fewlarge`, 16,000 on `re_lnorm1_J30`, 8,000 on `ct_geom_J50`, 5,600 on `ct+_lnorm1_J30`,
  4,000 on `ct_lnorm1_J30`, 2,000 elsewhere: 207,600 fits (187,600 point, 16,000 LTMLE, 4,000
  JK1).
- **Candidates** (7): `rules.CANDIDATES`, in the plan's list order: the lead, lead/W, F3, F3 at
  0.01, rev 4's `V3c/Ktest_css@rT`, `V3c/Ktest_css` without a gate, today (`V0`, raw `J`).
  Candidates 4 to 7 are controls and never selected. `rules.py` computes each from the stored
  scalars; candidates 5 to 7 are checked against D1's `family.readout` replicate by replicate
  (`test_d2_select.py`).
- **G4 mutations** (`rules.MUTATIONS`): the lead with one component swapped, at the witnesses of
  plan section 8, printed and never gating.
- **Seeds**: replicate `rep` of cell `c` draws from `default_rng(SeedSequence([crc32("d2:" + c),
  rep]))`, disjoint from D1's `crc32(c)`, `fable:`, `pilot2:`, `pre2:` and the smoke's
  `d2smoke:`; learners take `random_state=rep`; LTMLE draws as D1 (`generate_state(1)`).
- **Truths**: `truths.json` (`python d2.py truths`), D1's `point_truth` at the same seed; every
  value equals D1's except the ATT of `mix6` and att concentration, now equal to the ATE
  (0.14461; D1 recorded 0.14410) because the propensity there reads only cluster membership, as
  D1's own comment states. D1's code took the covariate propensity there. No D1 ATT reading
  gated, and the error (0.0005) is small beside the SE (about 0.03). New laws `mix30`, `ctk12`,
  `ctk36` take the same rule.
- **The rule**: `d2_select.py`, its docstring and the readings below. It evaluates every option
  of decisions (a) and (b) and prints each verdict.
- **Decisions**: `decisions.json` records Eric's answers (`"a"`: `"i"`, `"ii"` or `"iii"`; `"b"`:
  a key of `d2_select.OPTIONS_B`; `"c"`). The run does not read it. It is committed before anyone
  reads a D2 unit file. While (a) or (b) is unset, `d2_select.py` refuses any read that loads a
  unit with the seed prefix `d2:`, `--allow-partial` included; partial reads work on smoke
  prefixes only. Every `d2:` unit must record the plans commit pinned as `RUN` in
  [brief.md](brief.md), clean, at cleverly `7fec4e78`; `d2_select.py` refuses otherwise.
- **Run guard** (`d2.py run` without `--smoke`): refuses unless the plans tree is a git checkout
  at a recorded commit with no change under `d2/`, `../screen/cand3.py` or S1's `_law.py`,
  cleverly-tmle is at `7fec4e78` with `src` and `tests/studies` clean, and no `--reps`,
  `--cells`, `--unit` or seed prefix other than `d2:` is passed. Every unit file records the
  provenance.

## Estimators and what is stored

Estimators, learners and the LTMLE and JK1 paths are D1's (`../d1/declaration.md`, "Estimators
and what is stored"). Per replicate and estimand the unit files (`DIR/<cell>/<a>-<b>.npz`, 250
replicates a unit) store D1's scalars (estimate, truth, the library's variance, SE, interval,
df, label, floor and count; `J`, `I`, the curve ICC, Ktest's outcome, the largest centring share,
the ANOVA p-value), D1's six variances and 21 count columns, and `Tw`'s p-value (`pw`), statistic
(`tw_T`), reference scale and df (`tw_c`, `tw_nu`), the number of clusters of two or more rows
(`nmulti`) and Ktest's branch (`kt_branch`: 0 none, 1 chi-square, 2 fallback). No per-candidate
readout and no per-cluster sums are stored (plan section 4, "Stored"). Errors are recorded per
replicate with the CPU time.

## Readings of the design (where the plan leaves a choice)

1. D1's readings 1 to 12 (`../d1/declaration.md`) hold unchanged.
2. **`mix30`**: `mix6`'s law with 30 of 100 clusters at propensity 0.9 (`cells.MIX30`), the
   indicator as covariate `v`; ATE, arm means and ATT.
3. **`re+_equal100`**: D1's `re+` law on equal100; a rule 1 cell.
4. **`ctk12_equal40`, `ctk36_equal40`**: D1's `ctk` law with 12 and 36 treated clusters of 40.
5. **`Tw`** reads the estimate's centring shares (the treated weights for `att`), as V3 does;
   `../screen/rank5.py` took the weight shares, which differ only for `att`, which never gates.
6. **Ktest's fallback**: designs whose only cluster of two or more rows is a giant (giant0.1 to
   giant0.9, `attc`) take the fallback, so the lead's label count there is the arm count, as
   D1's `Ktest_css` read it (smoke.md section 2). `kt_branch` records it, and L3 does not fire on
   it.

## Readings of the rule (`d2_select.py` docstring)

1. **(D-c)'s identity** compares the candidate's variance (V3; V0 for today; the library's own
   on JK1 cells) with the library's variance to 1e-12 relative in every replicate. A boundary
   replicate, where the library withholds its variance, breaks the identity, so (D-c) cannot
   apply to a cell that has one. Owner rows: X151-F3 for `iid_floor9` and `iid_floor10`, X151-F6
   for every other cell (plan section 4).
2. **Rule 1's identity** is V3 against the library's variance in every replicate with a library
   variance; boundary replicates are counted and printed.
3. **(D-d)'s pool** takes only gating readings; a reading (D-b) or (D-f) reports does not enter
   it.
4. **Reported readings** ((D-b), (D-f)) print coverage and SE ratio over the supported
   replicates with their intervals, and no verdict.
5. **A G4 mutation fires** (plan section 8, G4) when its witness reads `supported` in at least
   95% of replicates and G1 over all replicates fails or the coverage upper end is below 0.935;
   when it reads `supported` in 50% to 95%, and G1 over the supported replicates fails or their
   coverage upper end is below 0.935; or, below 50%, when the supported replicates' coverage upper
   end is below 0.935, or their SE-ratio lower end is below 0.93, or their coverage lower end is
   below 0.92. G1 reads both sides of the band (an SE-ratio lower end above 1.07 fails it as one
   below 0.93 does). The printout names every clause that fired. The middle band was added before
   the run (design review 1, finding 2): `no condition` at `ltmle_iid_giant0.5` reads `supported`
   in about 93% of replicates and fails on the too-wide side, which the anti-conservative clauses
   alone could not see. At `ctk4_equal40` the `raw J` and `total mass` mutations fire on the
   too-wide side as well as on coverage (`Tw` rejects in about 37.5% of ATE draws); their declared
   power is the coverage clause's (finding 3). No threshold moves.
6. **Rule 4's order** is the order decision (b) fixes (`OPTIONS_B`); under the recommended answer
   only the lead is selectable.
7. **Errors**: an errored replicate leaves every denominator; a cell with more than 0.5% errored
   replicates is printed for diagnosis before selection.

## Smoke (smoke.md)

All 61 cells run with no error; rule 1's identity holds to 5.5e-16; the library floors equal
`cells.FLOORS`; (D-b)'s assertions pass on 850 replicates of the 17 `att` cells; the selection
script reads a partial run end to end; its tests pass.

## Cost

At D1's measured CPU a replicate (point 0.145 s, LTMLE 0.101 s, JK1 0.162 s): 8.2 CPU
core-hours, about 9 core-hours of wall. Unit files about 170 MB.

## Placement

Cloud, two run-only runner threads, `--shard 1/2` and `--shard 2/2` (`d2.py plan`: 416 units and
103,850 replicates, 415 units and 103,750; cost-balanced to within 0.1%): about 4.5 core-hours
each, about 70 minutes on 4 cores. Each pushes its unit files to its own branch,
`claude/x151-f1-d2-results-shard1` and `-shard2`, under `rows/X151/fixes/F1/d2/result/units/`:
two runners and the row thread pushing to one branch would race, and a run-only thread should
not resolve merges.

## After the run

The row thread merges both shards' unit files into one directory, checks `decisions.json` is
committed, runs `python d2_select.py DIR --json d2_select.json` (output to
`result/d2_select-output.txt`), writes `result/result.md`, and takes the table to plan rev 6
(plan section 4). If no selectable candidate passes, the table goes back to plan review.

## Open points for the row thread

- Eric's answers to decisions (a) and (b) go into `decisions.json` before any unit file is read.
- `ct_geom_J50` EY0 is the reading most likely to fail the lead (plan section 4, "Expected
  outcome", about 0.65).
