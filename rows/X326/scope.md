# X326 Decide which levels the plain omitted-variable limits may claim

Opened on 2026-12-23 by the X321 plan review (finding 3).

## Why

`omitted_variable_bounds` on an estimate with no special feature, such as the ordinary complete-data ATE, asks the evidence registry
nothing (`_limit_reading`, `src/cleverly/sensitivity/omitted_variable.py:1769` at cleverly-tmle `6a08da3d`). Its limits print
with no reading, so a user cannot tell what was measured. Two studies cover it:

- `omitted-variable-bound-se` (`tests/studies/omitted_variable_bound.py`): ATT, ATC and ATE, a linear law, in-sample GLM, n = 1,000,
  strengths .5 and .3;
- `omitted-variable-bound-plugin-se` (`tests/studies/omitted_variable_bound_plugin.py`).

Both read plus or minus 1.96 SE, which is one-sided .975. The default limit is one-sided .95.

## Found while planning (2026-12-24): a coverage defect

The limits of a binary arm mean (`ey1`, `ey0`, and the regime, shift, stratum and learned-rule values that share the code) read the logit scale at
the moved end of the bound, and can cover far too little: .87 where .95 is stated, at cf_y = cf_d = .5 ([evidence/repro.py](evidence/repro.py),
[evidence/pilot.csv](evidence/pilot.csv)). The repair is Part A of [plan.md](plan.md), and it may merge alone.

## What the plan must settle

1. Whether the plain bound gets registry rows, by which estimands, learners and fold schemes, and at which levels and strengths.
2. What an ordinary fit outside those cells prints. A row makes many fits descriptive that print no note today.
3. Whether new cells are needed at .95. X321's study D (`ovb-limit-default-level`) is the pattern.
4. Whether the plain E-value needs the same.

## Not in this row

X321 makes the width of an in-sample outcome model reach these limits. Implement after X321, which adds the level axis.
