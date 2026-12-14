# X151-F5 d5: independent design review

Reviewed before launch, at plans `4938b94f` and tmle `db1ffa44cc`. The material read:

- all of `d5/`;
- plan.md §6b, including the rev 5.3 addendum;
- `d4/review-rule6.md`, `d4/declaration.md` and `d4/result/select-output.txt`;
- the tmle diff `4081fe7676..db1ffa44cc`.

## Verdict

**Ready after listed fixes.** The fixes are F-1 and F-2 below. Both are design decisions for the row
thread, and they must be made blind to outcomes and before launch. This review does not make them,
and `RUN=` stays unset. Everything mechanical checks out: the brief, the seeds, emulate parity, the
tests and the mutation control.

## Findings

### F-1 (moderate): the ATT readings whose intervals D5 changes most are routed, and the gated rules never read them

`route_rep` routes on `label_factor(...)[1]`, which is t_c_fac. For the ATT, t_c_fac is still the
control-only count. I re-ran the routing on the smoke stream (`x151-f5-d5-smoke`, 300 replicates
per cell, draws only):

| reading | p1 t_c_fac | p1 t_c_lab (pooled) | median pooled |
| --- | --- | --- | --- |
| S0.01_2 ATT | 1101 | 50.2 | 68 |
| S0.02_2 ATT | 870 | 120 | 141 |
| S0.02_3 ATT | 517 | 278 | |
| S0.03_3 ATT | 474 | 450 | |

All four are routed (p1 ≥ 400) on t_c_fac. On the pooled count, the first three would be gated.

- In S0.01_2 and S0.02_2 the df cap falls from about t(600) to about t(65) and t(145). These are
  the largest interval changes D5 makes.
- Rules 1' and 2' never read these readings. Rule 5 reads them only as a separate finding, so they
  cannot affect the selection.
- The declaration says routing "is unchanged" (item 1). That is true. Its line 116, "the unchanged
  rules read the result", is false for these cells.
- Plan 6b.4 justifies routing because routed readings have a multiplier ≤ 1.011 and "barely test
  the correction". That holds for the factor, but not for the label and df cap that D5 changes.

These fits are also anti-conservative against the pooled theory. The factor is (2+b)/≈600 on
vs_att, while the pooled leverage is about 1/65, a shortfall of about 1.4% of the half-width at
b=0. The t(64) cap widens the interval by about 1.7%, so the net effect is probably small, but no
gated rule measures it.

Options for the row thread:

1. Route only when min(p1 t_c_fac, p1 t_c_lab) ≥ 400 (or p1 of the label count). That gates
   S0.01_2, S0.02_2 and S0.02_3 ATT.
2. Keep the current routing and state in the declaration that the df-cap change in these cells is
   read only by rule 5. Rule 5's verdict on them then counts as evidence for the D5 label.

Option 1 adds cells to the ATT group's c_lab bands. It should be decided from the draws only, as the
routing already is.

### F-2 (moderate): P(rule 6') ≈ 0 depends on the OC's ATT bands, which do not model D5's count

`precheck.py` takes rules 1', 2' and 3'(b) for the ATT from `probes/r52_oc.py` on D3, with bands on
the control-only count. Two effects of the pooled count are missing.

- **Newly supported fits.** These are fits with vs_att < F but pooled ≥ F. In D4, about 5,700 of
  68,000 ATT fits had c_lab < 20. Under D5 many of them enter the support, and they are the fits
  whose multiplier (on vs_att) is largest.
- **A higher df cap where pooled > vs_att.** At vs_att ≈ 7, for example, the cap moves from
  t(4)-t(9) to t(≥19).

The coverage of those fits under D5 is unknown. It could fall between shipped (0.84-0.90) and D4's
corrected values. That could raise the b selected through the ATT, or make F=20 fail. Then rule 6'
is live, because F=25 passes 3'(a) with P ≈ 0.41 only (ATE 0.9898). The r̂ part of rule 1' divides
by t(df), so it cannot see the df change; only the binomial parts of rules 1' and 2' can.

The forecast should be stated as conditional on the OC's ATT bands, not as P(rule 6') = 0.000.
Alternatively, the OC could add a band for the newly supported fits from an outcome-blind simulation
on a fresh stream; the precheck laws suffice. I did not compute D4 coverage under the D5 count,
because that would be tuning on viewed data.

### F-3 (minor; agree with the declaration): the clustered ATT label on the row pooled count

In theory, under Gaussian residuals the Satterthwaite df of a cluster-summed variance is its
cluster-sum count, so max(c_lab − 1, 1) on the row count overstates the df. In practice:

- On clustered fits the reference df is min(F1 df, cap), and F1 df = max(K_df − 2, 1) ≈ 98 for
  100 clusters. The row cap therefore binds only where vs_att − 1 < 98. Those are the sparse
  L-id, ATT30-id and mix6_id fits, where the interval is about 1-5% narrower near the floor than
  a cluster-sum cap would give.
- The cluster leverage bias belongs to the factor, which already reads vs_cl.
- A cluster-sum label would remove about half of ct_equal100 at F=20 (share 0.4965), and ct
  over-covers.
- Two checks test the choice: the rule 1' c_fac < F bands of the clustered cells, and the twin
  test, whose stratum includes the ATT of the 12 `_id` cells, matched on pooled c_lab.

The departure from the review's wording (declaration item 2) follows plan 6b.3 and the F1 decision,
and I agree with it. `d4/review-rule6.md` also says the pooled count is "≥ the control-block count".
That is false in general: it holds exactly when n_t + 2S_c ≥ vs_att, which I verified. The
declaration states it correctly.

### F-4 (minor): rare-treatment cells S0.01_2 and S0.02_2

The behaviour matches the declaration. The pooled count falls near n_t (65 and 147 against 599 and
585), the fits stay above every F of the grid, and the df cap tightens. The smoke found 14 of 228
ATT fits below the control-only count, in S0.01_2, S0.02_2 and 2 fits of S0.02_3. Under the current
routing, rules 1' and 2' do not test these changed intervals; see F-1.

### F-5 (acceptable residual risk): tuning on viewed data

D4's 3'(a) failure on viewed data motivated the change. Even so:

- the remedy comes from theory (the leverage of the pooled contrast column);
- it was declared before the run;
- the precheck is blind to outcomes;
- the thresholds and rules are unchanged;
- the stream is fresh.

The exploratory table in `d4/review-rule6.md` (D4 coverage by c_lab bin) is viewed data, and no D5
choice should cite it. Neither the declaration nor `d5/` relies on it.

### Nits

- Plan rev 5.3 addendum: "the d5 precheck found no fit below it" is true only on the precheck
  stream; the smoke found 14. Not edited, because the file is outside `d5/`; the declaration (lines
  108-110) already says this correctly.
- Declaration line 116: see F-1. Left unedited, because the correct wording depends on which F-1
  option is chosen.

## Checks that passed

- **Data-generating law and controls.** `d5laws.att_pooled` builds the pooled column (w on treated
  rows, h on control rows), and `label_factor` assigns c_lab = pooled and c_fac = vs_att (or vs_cl).
  The library (`_arm_leverage._estimand_blocks`, the `(factor, label)` members) gives the same
  counts.
- **Witness and mutation.** Setting c_lab = c_row fails 3 tests, as the declaration states. The
  dominant-row, weighted-clustered and one_rep ATT tests have nonzero witnesses.
- **Emulation.** `d5.emulate`, `_mover_t`, `_with_df` and `_t_df` are byte-identical to `d4.emulate`
  apart from a docstring. The library's `_emulate` port is pinned against the d4 table, and the fit
  tests take the multiplier from `factor_count` and the cap from `label_count`. The shipped library
  at db1ffa therefore reproduces d5.emulate. The precheck plumbing difference is 0.
- **Tests.**
  - `test_d5_select.py` passes 27 of 27 against the brief's pin `a8e33bfe`. Against db1ffa,
    `test_emulate_keeps_shape_and_caps_df[ate-mover]` fails, as expected, because db1ffa already
    applies the correction to `e.ci`; the pin is right.
  - tmle `test_arm_leverage` passes 40 of 40 at db1ffa.
- **Seeds.**
  - Streams checked: d3, d3-select, d3-smoke, d3-smoke-ctl, d4, d4-select, d4-smoke, d4-test, d5,
    d5-oc, d5-select, d5-smoke and d5-test.
  - The 63 cell names have no crc32 collisions, and no stream entropy equals a cell crc.
  - The OC seed 20261212 is distinct.
- **Cell sizes, sample ladder and replication.** Unchanged from D4. Rule 3'(a) under D5's count
  passes at F=20 (ATE 0.9969, ATT 0.9961). The OC gives plug-in b=0, F=20 in 0.957 of runs, and D3
  − 0.005 gives b=1, F=20 in 0.839, both subject to F-2.
- **Runner brief.** The brief is mechanical and complete:
  - the sklearn<1.10 pin and assert;
  - library pin `a8e33bfe`;
  - a foreground poll with fallbacks;
  - a checkpoint push every 6 polls with a rebase-retry loop;
  - restart and resume;
  - scratch cleanup;
  - the report target.

  `RUN` and `RUN_B` remain unset in the form `d5_select.py` reads.
