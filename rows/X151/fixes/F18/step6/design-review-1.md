# sparse-arm-support revision F18, step 6: design review 1

2026-12-21, Opus design review of `declaration.md` (DRAFT) at plans `d97bd4cb`. The study code
reviewed is cleverly-tmle `claude/x151-f5-v0212` at `51c2c10e`, which has the step 6 commits
`c6cacf52`, `9dc0d0e1`, `effed359` and `51c2c10e` on top of `96d25cc5`. I changed no code and did
not edit the declaration. Eric's decisions of 12-21 are taken as given: R1s with k_min 20, rule v3's
constants, A3_ATT reported, O-3, O-4, O-6 and E1.

Inputs:

- `declaration.md`, `gcp-runner-brief.md`, `probes/` and `out/` beside this file;
- F18 `plan.md` rev 5 (steps 1, 6 and 7);
- F5 0.2.12 `plan.md`, `results-v3.md`, `diagnosis-5c.md`, `diagnosis-review-1.md` and its
  remediation, and `pilots-brief.md`;
- `progress.md`;
- `guide/studies.md` ("Sizing", "Never game", "Coverage readings");
- the study module, `sparse_arm_support_laws.py`, the inputs JSON and the unit module at
  `51c2c10e`, each diffed against `96d25cc5`;
- P04's `a10.jsonl.gz`, for the SuperLearner timing.

**Reruns.** All of them read committed records or the session's pickles of the step 5c dev and
held blocks (`diag5c/sw_{dev,held}.pkl`). None fitted a draw, and together they took under 10
core-minutes. The scripts and their outputs are in `probes/review1/`:

- `devatt.py` reads the E1 cells' rule 1′ bands and rule 3′'s shares on dev and held at the
  shipped key, the way `held_inputs.py` reads them. The held side reproduces `inputs()`
  exactly.
- `q4.py` recomputes rule 1′ and rule 3′ (a) under other inputs, other R and fixed truths.
- `q4b.py` gives each band's own chance of rejection.
- `q4c.py` gives the expected forecast after a fresh extension of the pilot.

## Verdict

**Every number in the declaration that I recomputed reproduces.** The sizing rule, `sized_R`, the
held forecast table, the control powers and the family product of 0.006 / 0.217 / 0.642 all match.
The new laws are what the plan says they are. The derived intervals and the paired controls are
wired correctly, and each has a unit witness that fails when it is wrong.

**The design is not ready for step 7.** These need fixing first:

1. **Question 4 (B-1).** The ATT gates' low forecast does not come from L0.01_noid's band. It comes
   from reading 20 small bands off one 600-draw block. A larger R makes it worse. A cheap fresh
   read is the fix, and the declaration's list of options leaves it out.
2. **The F5 factor has no counted control.** Replacing `raw` with `bare` stacks both fixes, so
   the F5 factor is no longer witnessed on its own (M-1).
3. **Five controls were re-specified after reading.** Each change makes the control easier to
   fire, and none is listed as a post-hoc departure (M-2).
4. **M2, M3 and the null should be reported witnesses, not counted controls** (M-3, M-4).
5. **Two shared-test edits removed the guards on the gates that now forecast low** (M-5).
6. **The pilot fill can admit gated cells at N_max far below the sizing target**, and it ends with
   no go/no-go for Eric (M-6).

There are also eleven minors (m-1 to m-11). I found nothing that games a validation test as
written. M-2 and M-5 are the two places that come closest, and both are fixable by disclosure and
explicit guards.

## Blocker

### B-1. The ATT gates' forecast is an artefact of its inputs, and one of the listed options makes it worse (question 4)

**Is L0.01_noid's 0.917 a real undercoverage? It is not established, and it is not what drives
0.462.**

| source | L0.01_noid ATT, [F_att, 2F_att) | coverage (SE) | z against 0.935 | 99% CP interval |
| --- | --- | --- | --- | --- |
| held (the forecast input) | 132 / 144 | 0.917 (0.023) | −0.80 | 0.839-0.965 |
| dev, shipped key | 135 / 144 | 0.938 (0.020) | +0.12 | 0.866-0.978 |
| dev + held | 267 / 288 | 0.927 (0.015) | −0.52 | 0.878-0.961 |
| D7 (pre-R1s, 2,400 draws) | 611 / 642 | 0.952 (0.009) | +1.98 | 0.926-0.971 |

- **Dev and held agree** (Fisher p = 0.65; D7, dev and held together, χ² p = 0.24).
- **The E1 [F_att, 2F_att) band pooled over the eight cells reads 0.952 on held and 0.959 on dev.**
- **The low band changes from block to block** (`q4b.txt`), which is the signature of sampling
  noise across 20 bands:

  | band | held | dev |
  | --- | --- | --- |
  | ATT15_0.85_noid [F, 4F/3) | 0.966 | 0.929 |
  | ATT15_0.8_noid [2F, 4F) | 0.966 | 0.935 |
  | SATT0.03_3 [2F, 4F) | 0.986 | 0.928 |
  | ATT30_0.9_noid [F, 2F) | 0.933 | 0.974 |
  | L0.02_noid [F, 2F) | 0.967 | 0.936 |

- **The guide does not allow narrating this reading.** `guide/studies.md`, "Coverage readings":
  confirm an under-coverage reading on at least 3,000 disjoint draws before narrating it. This one
  rests on 600 draws, and the declaration calls it the driver.

**What drives 0.462.** Rule 1′ fails when the smallest of 20 band p-values is at or below
0.01/20. At its run count of 576, L0.01_noid's band rejects only if it reads at or below 0.898.

- **Fixing L0.01_noid's band at its held point barely moves the forecast.** With the band's
  truth set to 0.917 and every other band left predictive, rule 1′ reads 0.589. With the truth at
  0.95 it reads 0.623 (`q4.txt`). The band is worth about 0.03 of the forecast.
- **The rest is the Jeffreys posterior's tail on the other small bands.** On held, the bands'
  own chances of rejection are 0.26 (L0.01_noid [F,2F)), 0.16 (ATT15_0.8_noid [F,2F), 47 fits),
  0.10 (ATT30_0.9_noid [F,2F)), 0.08 (L0.01_noid [2F,4F)), and so on.
- **On dev, other bands carry the weight, and dev alone forecasts 0.370.**
- **Plug-in at the held points: 0.939.** Plug-in at the dev + held points: 0.994.
- This is diagnosis-5c 2.3's finding again: a predictive rule cannot be met from a 600-draw
  pilot.

**Rule 3′ (a) on the ATT is the same kind of artefact.**

- **The law share has not moved.** Held reads 0.9921, D5's thousands of pre-R1s draws read
  0.9923, dev reads 0.9958, and dev + held reads 0.9940.
- **The forecast fell from 0.984 to 0.731 because N fell from 2,000-4,000 to 600.**
- **R is not the lever.** The forecast is 0.731 at the declared R, 0.738 at 4R and 0.740 as
  R → ∞. The plug-in at the held points is 0.996.
- **Its R is not fixed by E1.** The rule 3′ cells' R was set by Eric's "twice R" call of 12-16.
  The declaration's "both gates' R is fixed by E1" is wrong for this gate, though it does not
  matter, since R is not the lever.

**The options, on statistical merit:**

| option | effect | assessment |
| --- | --- | --- |
| Larger R for the ATT gates | Rule 1′: 0.462 → 0.259 at 2R → 0.051 at 5R on held. On dev + held: 0.827 → 0.666 → 0.229. Rule 3′ (a): 0.731 → 0.740 at most | **Counterproductive.** More draws give rule 1′ more power against whatever posterior mass sits below 0.935, and they leave the input's uncertainty where it is. It is also "buying replications" in the guide's sense |
| Report the ATT gates with a measured shortfall, as A3_ATT | — | **Not supported.** A3_ATT had a consistent shortfall: SE/SD 0.970 on both blocks, pooled 0.970 ± 0.020. Here no shortfall is measured; the pooled points pass. Turning a gate into a report because its forecast is imprecise drops a gate |
| Raise F_att | Narrows the ATT claim. It also raises the ATT labelled share, which **fails rule 3′ (a)**: rule v3 already failed rule 3′ at F_att 28 and 32 on dev | **Rejected.** There is no evidence for it, it is a second post-hoc floor call after D-5, and it breaks the other ATT gate |
| Run with the figure stated (12-16 precedent) | Plug-in 0.939 / 0.996. Predictive 0.462 / 0.731 on held, 0.827 / 0.986 on dev + held | **Acceptable, but premature.** The inputs are one block that has been read five or more times |
| **Fresh forecast extension of the E1 and rule 3′ cells** (new) | See below | **Recommended** |

**The fresh extension: what it costs and what it buys** (`q4c.txt`, 150-300 simulated pilots
each). The cells are the eight E1 cells and the three rule 3′ cells (`iid_equal100`,
`iid_equal100_noid`, `ct_equal100`). Each pilot adds fresh draws to held, assuming the truth is at
the dev + held points:

| fresh draws per cell | rule 1′ predictive: mean, q10-q90 | rule 3′ (a) predictive: mean | cost |
| --- | --- | --- | --- |
| 1,200 | 0.79, 0.60-0.92 | 0.970 | about 13,200 draws, about 1 core-h through the study's `one_rep` |
| 2,400 | 0.87, 0.71-0.98 | 0.992 | about 26,400 draws, about 2 core-h |

If the truth is at the held points, the means are 0.68 and 0.85 at 1,200, and 0.76 and 0.90 at
2,400. **Rule 1′'s predictive will stay in the 0.8s even with good data,** because it is a minimum
over 20 small Holm bands. That is a property of the forecast, not a reason to hold the run.

*Fix (before step 7):*

1. **Run the extension.** Fit 2,400 fresh draws of each of the eight E1 cells and the three rule
   3′ cells through the step 6 study's `one_rep`, as `controls_cells.py` does, on a new stream
   `[18, 8, root, rep]`. Dev is 5, held is 6 and the pilots are 7.
   - L0.01_noid then reaches 3,000 disjoint draws, the guide's bar for narrating an
     under-coverage.
   - It is about 2 core-h, against a gated core block of about 14-20.
2. **Refile `att_rule1` and `rule3` from held + fresh.** Report dev as a sensitivity only, since
   it was the selecting block. State the predictive and the plug-in for both gates.
3. **File the decision rule before the read:**
   - **Card to Eric** if any of these holds:
     - rule 1′ itself (Holm at 0.01 against 0.935) rejects a band on held + fresh;
     - L0.01_noid's [F_att, 2F_att) point on held + fresh is below 0.92;
     - rule 3′ (a)'s held + fresh law share is below 0.99.

     Each is a confirmed shortfall. Only then is a stated limit consistent with A3_ATT on the
     table.
   - **Otherwise, run at E1's R** with both forecasts stated, under the 12-16 precedent.
4. **In the declaration, remove "larger R"** from the options, correct the E1 attribution of rule
   3′'s R, and stop attributing 0.462 to L0.01_noid's band.

## Majors

### M-1. `bare` stacks both fixes, so the F5 factor has no counted control (question 1)

`out/controls.json`, at the registered band counts, either group:

| interval on the near-floor band | what it removes | con | arm | P(fire) |
| --- | --- | --- | --- | --- |
| `uncorrected` (the old `raw`) | the F5 factor | 0.931 | 0.933 | 0.535 |
| `raw` g, shipped factor | R1s | 0.930 | 0.926 | 0.736 |
| `bare` | both | 0.899 | 0.890 | ≈ 1.0 |

- **No mutation that isolates one fix reaches power here.** `bare` fires because it removes both.
  It is a valid witness that the near-floor gate catches the 0.2.11 interval. That is a real
  regression scenario, and the gate semantics ("either group") are the band's own.
- **But `bare` replaces a control whose target was the factor.** The study now has no counted
  witness of the factor:
  - R1s has `uncal` and M1;
  - the factor has the library's `tests/unit/test_arm_leverage.py`, and nothing in the study.
- **This is itself a finding.** Under R1s, the factor is worth about one coverage point at
  c_lab ≥ F.
- **`uncal` is the right kind of replacement.** It isolates R1s, and among the candidates that do,
  it was taken at 0.930, not at the "neither" candidate's ≈ 1.0. `bare` departs from that pattern
  without saying so.

*Fix:*

- Describe `bare` as "the 0.2.11 interval (both fixes removed)".
- State that the factor alone no longer fires a coverage gate (P = 0.535 near-floor, 0.08
  boundary).
- Add a count-form witness of the factor, in the style of `weights_ignored`, with its bar derived
  from the formula before any read:
  - On the near-floor band every supported fit has c in [F, 4F/3), so m = 1 + 2/c ≥ 1.075 (b = 0).
  - Fire when the median half-width ratio, shipped over uncorrected, on near-floor supported fits
    is at least 1.05. The margin is for the df cap on weighted fits and for clustered t.
- Alternatively, name `test_arm_leverage.py` as the factor's witness and report the uncorrected
  coverage. Say which in the declaration.

### M-2. Five controls were re-specified after their registered form was read, each toward firing (question 1)

**No numeric bar was lowered on the same statistic.** `COVERAGE_BAR`, `STRATUM_BAR` and the null
band are unchanged. But in each case below, the statistic or its condition changed after a read
showed that the registered form would not fire:

| control | registered form (rev 5.2 / F18 plan step 7) | read | new form |
| --- | --- | --- | --- |
| `raw` → `bare` | boundary band, both groups, factor removed | P = 0.001 | near-floor band, either group, both fixes removed |
| `wrong_arm` | coverage of the newly supported fits | 0.944 on 107, P = 0.39 | labelled-share drop ≥ 0.10 |
| M1 | SE/SD ≤ 0.93 | dev 0.929 / 0.932, a coin flip | paired width ratio ≤ 0.95 |
| M2 | SE/SD ≤ 0.90 | 1.036 | paired width ratio ≤ 0.95 |
| M3 | coverage ≤ 0.90 | 0.963 | paired width ratio ≤ 0.95 |

For a mutation control, firing is passing. So each change makes the control's gate easier to pass,
which is the guide's "Never game" test. Each one is needed, because a control that cannot fire
under a working fix has to be replaced (review 1, B-1). But they are post-hoc calls of the same
kind as D-1 to D-6.

- **Were the bars set before their readings?**
  - `CONTROL_WIDTH_BAR`: `controls_cells.py` ran through `control_reading` with the bar in
    place (output 18:12Z), so "set before the paired read" is consistent with the records.
  - But `c6cacf52` holds the bar and the readings in one commit, so the history cannot show
    the order. The unpaired M2/M3 readings come from the same probe run.
  - `WRONG_ARM_SHARE_DROP`'s comment quotes the dev reading it was set beside.
  - The session scratchpad also holds two earlier re-reads (`controls_normal.json`,
    `controls_t99.json`) with other reference intervals for the m = 1 candidate (stratum P 0.964
    and 0.919). The committed re-read uses the library's own recorded interval (0.712), the least
    powerful of the three. That is the honest choice, but the forks are not disclosed.

*Fix:*

- List the five as declared departures D-7 to D-11, each with the registered form, its read and
  why the new form tests the same component.
- Put the list on Eric's step 7 card.
- In future, commit a control's bar in a commit before the probe that reads it.
- Name the reference-interval forks in section 10.

### M-3. M2 and M3 should be reported witnesses (question 2)

**They mutate less than their names say.** `calibration_control` patches only `calibrate`, the
level-set fit:

- M2 shuffles the score;
- M3 fits 1 − 1(A = a).

`level_rescaled` then rescales each of those level sets with the **true** indicator and keeps ĝ's
shape. Both mutations therefore come out as "a wrong partition, still balanced". With
pool-adjacent-violators on a random or reversed score, that is close to one global level set,
which is why they narrow by only 6-7% against M1's 16%. M3 does not test "calibrated against the
wrong indicator" in the step that sets the weights.

**Reasons to report them rather than count them:**

1. **The bar has no derivation.** It sits 0.007-0.008 from M3 and 0.017-0.019 from M2. A
   derivation exists after the fact: on the scale cell (SE ratio ≈ 1.00), a narrowing of about
   5% is where the registered lower-end gate starts to fail at R ≈ 5,600. The declaration does
   not make that argument, and making it now would be a post-hoc justification.
2. **The thing they witness is already witnessed.** The library's U4 tests
   (`test_propensity_calibration.py`) check that M1-M3 fail on exact fixtures. The study's
   `test_the_calibration_controls_change_the_fit` checks that each mutation moves the width
   while ψ stays fixed. Counting M2 and M3 in the registered verdict adds no power, since each
   reads 1.000.
3. **Counting them exposes the verdict to a design artefact.** If a fresh draw's partition pools
   differently, a 0.95 bar 0.008 from the reading could fail with nothing wrong in the library.
   That chance is small: the predictive power is 0.9997, the bootstrap SD 0.0015 and the reading
   paired. But it is not a defect test.

**Keep M1 counted.** It is gate-relevant: it narrows by 16%, and its unpaired SE ratio is 0.93 on
dev.

*Fix:*

- Move M2 and M3 out of `MUTATIONS` into the reported block. Report the paired width ratio, the
  SE ratio and the coverage.
- Rename M3's description to "level sets fitted against 1(A ≠ a); rescaled on the true indicator".
- Keep R at 400.

### M-4. The null should be a reported witness, read with its interval and the paired shift (question 3)

**The point check cannot carry a counted verdict:**

- At R 1,200 the null's SE ratio has a 99% interval about 0.12-0.16 wide, wider than the band's
  0.15. Its sampling noise is mostly the draws' own sd(ψ). On the 300 dev draws, the shipped
  scale cell read 1.113 and the null 1.110.
- **The only post-R1s null reading, 1.110 / 1.110, is outside [0.95, 1.10].** The forecast of
  0.944 passes only because it pools P03's 1,200 pre-R1s draws, which read about 1.02 / 1.00
  without them. Pooling an uncalibrated arm into the forecast of a control of the calibration is
  a questionable input.

**Do not resize the band.** It was filed in F18 plan step 7 before any read. Widening it now
loosens a bar after reading.

**Raising R would work numerically.** On the current inputs the predictive is:

| R | 1,200 | 2,000 | 2,400 | 4,000 | ∞ |
| --- | --- | --- | --- | --- | --- |
| predictive | 0.944 | 0.972 | 0.978 | 0.988 | 0.997 |

R 2,400 costs about 10-15 core-min. But the band reads an over-width quantity that this study
does not gate anywhere else; over-width is owned by X151-F5. And the post-R1s input says the
point is a coin flip on the upper edge.

**Also, the declaration's "0.944 is under `MIN_POWER`" is wrong.** `MIN_POWER` is 0.90. So the
unit test's exemption of the null is not needed (m-9).

*Fix:*

- Make the null reported.
- Raise its R to 2,400, so the reported 99% interval (about 0.09 wide) sits inside the band and
  says something.
- Report the mean √`shift` on its fits: the paired, almost noise-free measure of what R1s does to
  a correctly specified g.
- If Eric wants a counted null, count only a √`shift` bar fixed from theory before any read. Do not
  count the SE-ratio point.

### M-5. Two shared-test edits removed the guards on the gates that now forecast low (question 6)

`test_primaries_are_over_the_minimum_and_likely_to_pass` and
`test_the_family_forecast_is_the_stated_one`:

- **Before:**
  - every forecast above 0.98, except a named list (`att_pool`, `att_rule1`, `rule3a att`,
    `stratum arm`) held above 0.97;
  - `rule3a att` above 0.98;
  - the family in (0.87, 0.95) and stated.
- **After:**
  - only the calibration and coverage primaries outside `PILOT_PENDING` are held to 0.95;
  - the family is checked only for being stated in the docstring.
- **Bands, the ATT pool, rule 1′, rule 3′ and the mutations are no longer checked at all.**

The removed lines would fail at 0.462 and 0.731. Removing them pre-empts the Eric decision that
section 5 says is still open. The edit is disclosed only as "every non-pilot reading ≥ 0.95". Any
future input change could now drop another gate below 0.95 without a test noticing.

The other edits are needed, and none games a test:

- the 172,400 total;
- the D7 sums in `test_att_pool_mirrors_d7s_gated_cells`, which are gone because the inputs
  changed (m-10);
- the `wrong_arm` replacement;
- the seven added tests. Each has a nonzero witness or a boundary case. `wrong_arm` fires at 299
  and not at 301 mutated labels, and the derived intervals are checked at shift 1.44.

*Fix:*

- Restore a full guard:
  - every forecast except a named `STATED` dict is at least `SIZING_TARGET`;
  - each `STATED` entry equals its declared value to 3 dp and cites its decision, as the 12-16
    list did;
  - the pilot cells sit in `STATED` until the fill.
- Bring the family test's range back once the fill states the figure.

### M-6. The fill can gate cells at N_max far below the sizing target, and it ends with no go/no-go (question 5)

`sized_R` falls back to N_max whenever B-1's plug-in there is at least 0.90 (`effed359`; plan
6.2). That follows the M-3 remediation. On held, though, four pilot cells would register that way
with predictive passes well under 0.95:

| cell | predictive at N_max |
| --- | --- |
| `scale_rigidQ` (6,000) | 0.676 / 0.728 |
| `IS_S0.03_3` (12,000) | 0.656 |
| `ladder_n4000` (12,000) | 0.887 / 0.913 |
| `L0.04_id` (12,000) | 0.898 |

Together that is about 0.25 on the family.

O-4 gates rigidQ at a sized N up to 6,000, and I do not reopen it. But section 7 only says to
"update the family figure". It files no rule for what happens if the refiled family is low. The
project rule says not to run a long study likely to fail.

*Fix:* end section 7 with a filed step:

- Compute the refiled family in both forms, with B-1 resolved.
- List every reading at N_max with its predictive.
- Bring Eric the go/no-go card before the GCP brief is finalized.
- State in the card that the gated verdict's risk sits in the core block, about 14-20 core-h
  (m-6).

## Minors

**m-1. `uncal` is a valid control; record what it holds fixed.**

- It divides the shipped half-width by √`shift`, but keeps the calibrated counts (c, the label
  and the support mask) and the df.
- The exact uncalibrated replay reads P 0.937 against `uncal`'s 0.930, so the hybrid costs
  nothing.
- It fires because the shipped stratum (about 0.946) sits about one point above the bar, and at
  about 17,000 fits a true coverage near 0.935 reads a lower end of about 0.930.
- *Fix:* say both points in section 4.

**m-2. `wrong_arm` is a wiring witness, not a validity control.**

- The count form is sound. It can only fire if the arm count is read from the right arm, and the
  drop is about the shipped labelled share (0.18-0.21) whatever the law does.
- But its bar of 0.10 sits beside the reading it quotes.
- *Fix:* derive the bar, for example half the shipped labelled share's predictive lower bound.
  Call the control a wiring witness. Keep the newly supported fits' coverage reported, and note
  that under R1s the arm count no longer decides coverage.

**m-3. Sizing chases a flat predictive.**

- `iid_equal100` EY1 moves from 0.949 at 10,000 to 0.951 at 10,400. `A3` ate[1 vs 0] moves from
  0.950 to 0.951, and `ATT30_0.9_noid` from 0.949 to 0.952.
- At these R the predictive is input-limited; plug-in is 1.0 throughout. The extra draws are
  cheap, about 15 core-min in all, but R is barely the lever.
- *Fix:* print each sized reading's R → ∞ predictive beside its R in the forecast table, so a
  refile that tips one to N_max is not a surprise.

**m-4. The fill procedure, section 7.**

- `pilot-read` reports no draw count. Write N = n / `supported_share`.
- Keeping L0.04_id's held band counts while N becomes about 3,000 scales its band contribution by
  600/3,000. I checked the effect: `uncal`'s power and the stratum and near-floor forecasts move
  in the fourth decimal. It is conservative, but it is wrong. Keep a separate `N_bands` = 600, or
  rescale.
- Moving `scale_rigidQ` to reported also means removing it from `CALIBRATION` and `DECLARED_R`;
  the unit test asserts `DECLARED_R` equals the gated set. List those edits.

**m-5. Deviations from F18 step 7's table.**

- **Rounding R to multiples of 400.** This is acceptable as a study convention. Rounding
  `SL_scale` and `DRTMLE_scale` down to 400 widens their reported intervals by about 12%.
  `DRTMLE_scale` at 800 costs about 30 core-min more. Take it, or say why not.
- **A3_ATT in sample.** This is right. It matches the held and pilot readings that Eric's decision
  rests on. The plan's "8,400" was A3's R. `arm3`'s ATT equals its ATE, as the code says: the
  propensity reads v alone, Y reads (A, W), and W is independent of v.
- **`DRTMLE_scale` least-squares reductions.** State why the default is impossible: D2's outcome
  learner is a classifier, and DRTMLE refuses a classifier in the two signed slots. Also state
  that linear reductions are not the flexible Q_r the library's own docstring asks for in the
  treatment-correct regime. The reported reading then speaks for that configuration only.

**m-6. The cost basis.**

- **The SL block is scaled, not measured, as declared.** `SL_scale` at 456 s is 4 × the 12-10
  smoke's single 114 s fit.
- **A measurement on the same law exists.** P04 arm a10 (default library, g and Q, cross-fitted,
  n 8,000) took 296 s wall per fit (276-323 s, 120 fits). Its threading is not recorded. Cite it.
  It puts `SL_scale` at about 33 core-h, not 51, so the brief's 700 s stop is safe.
- **`att3` is understated.** Its 0.3 s is one dev replicate; the pilots brief measured `A3_ATT`
  at 0.72 s a draw. The effect is under 0.5 core-h.
- **The SL block (114 of about 125 core-h) gates nothing.** Every SL cell is reported. Say so in
  section 8 and on the card: the run's pass/fail risk costs the core block only.

**m-7. Laws checked, with no change needed.**

- `ladder_n4000` keeps the treated count in the sparse region (2,800 × 0.013 = 36.4, as on the
  scale law); `scale_n32000` doubles it to 72.
- `rigid_q`'s columns 0-6 and 0 × 4 are A, W0-W5 and A·W3.
- `_first_columns(1 + len(cov) − noise)` drops exactly the z columns.
- `v_only` is `C = inf` on v.
- The paired controls reuse the base cell's stream (`replicate_seeds(cell.pair, rep)`), and M2's
  permutation seed is the fold seed.

**m-8. The forecast's Holm form differs from the verdict's.**

- `att_rule1_pass` requires every sorted p-value to clear its step (`np.all(steps < P)`), which is
  Hochberg's condition.
- `att_rule1` (the verdict) uses Holm, which passes when p(1) > α/m.
- Here the two agree to three decimals, 0.462 each.
- *Fix:* use `P[0] > α/m`.

**m-9. Fix the false statement and the needless exemption.** The declaration's "0.944 is under
`MIN_POWER`" is false: `MIN_POWER` is 0.90. The null's exemption in
`test_mutation_controls_have_power` is moot under M-4. If the null stays counted, drop the
exemption.

**m-10. `test_att_pool_mirrors_d7s_gated_cells` lost its provenance pin.** The D7 sums are gone
because the inputs changed. *Fix:* pin the held sums instead: [F_att, 2F_att) over D7's twelve
cells. The E1 eight read 1,734 of 1,821.

**m-11. Section 5's table.** `L0.01_noid`'s [F_att, 2F_att) "at a run count of 576" is the
band's expected count at E1's R. Say so, and give dev's 0.938 beside held's 0.917 (B-1).

## Checklist

- **Data-generating laws:** as planned (m-7). The A3_ATT truth is correct.
- **Can each control show its target failure?**
  - Yes: `uncal`, M1, `att_weight` and `weights_ignored`.
  - `bare` shows the 0.2.11 interval, not the factor (M-1).
  - `wrong_arm` shows the wiring, not harm (m-2).
  - M2 and M3 show a partition mutation weakly (M-3).
  - The null cannot be read on a point (M-4).
- **Ladder and cell sizes:** predictive sizing is reproduced. The cells at N_max carry a low
  predictive (M-6). The raised cells are on a flat curve (m-3).
- **Replication counts and pass probability:** 0.217 over non-pilot readings, held. Rule 1′ and
  rule 3′ (a) are input-limited (B-1). Under the dev + held sensitivity, with the null reported,
  the non-pilot family is about 0.55, and with good fresh inputs it rises toward 0.6. The
  12-16-style "run with the figure stated" will be needed in any case.
- **Does every check have something to measure?**
  - `scale_IS` has no supported fit at F_is 160. It is reported, so this is correct.
  - The A0 replay is gone, as review 1 B-1 asked.
  - `hc2` and `row_factor` are still replayed and reported.

## Recommendation on question 4

**0.917 is not a demonstrated undercoverage.**

- **The readings are consistent with noise:**
  - held 0.917 ± 0.023;
  - dev 0.938 ± 0.020;
  - dev + held 0.927 ± 0.015;
  - D7 (pre-R1s) 0.952 ± 0.009.
- **The tests find no difference:** dev against held, p = 0.65; the E1 band pooled reads
  0.952-0.959.
- **The guide does not allow narrating it** on 600 draws.
- **It is also not what makes rule 1′ read 0.462.** Fixing that band at 0.95 still gives 0.623.
  The figure comes from Jeffreys tails on 20 bands of 47-511 fits from one 600-draw block. The
  plug-in is 0.939 on held and 0.994 on dev + held.
- **Rule 3′ (a)'s 0.731 is the same artefact.** The law share is unchanged (0.9921 against D5's
  0.9923). The plug-in is 0.996, and R → ∞ gives only 0.740.

**On statistical merit:**

- **Do not raise R.** It lowers rule 1′ (0.462 → 0.259 at 2R) and leaves rule 3′ capped.
- **Do not raise F_att.** There is no evidence for it, and it fails rule 3′ (a).
- **Do not move the ATT gates to reported.** No shortfall is measured, unlike A3_ATT.
- **Run a fresh forecast extension first.** Take 2,400 draws of each of the eight E1 cells and the
  three rule 3′ cells through the step 6 study on stream `[18, 8, root, rep]`. That is about 26,400
  draws, about 2 core-h.
- **Refile both ATT gates from held + fresh,** and file B-1's decision rule before the read.
  - **Card to Eric** only on a confirmed shortfall:
    - rule 1′ itself rejects a band on held + fresh;
    - L0.01_noid's band point is below 0.92 on its 3,000 draws;
    - rule 3′ (a)'s law share is below 0.99.
  - **Otherwise, run at E1's R** with both forecasts stated, under the 12-16 precedent.
  - **Expected outcome if the dev + held points are the truth:** rule 1′'s predictive about 0.87
    (q10-q90 0.71-0.98) and rule 3′ (a)'s about 0.99. Rule 1′ will stay in the 0.8s whatever the
    data, because it is a minimum over 20 Holm bands. That figure is the forecast's limit, not
    evidence against the run.
- **The risk is cheap to carry.** The gated verdict lives in the core block (about 14-20 core-h).
  The 114 core-h SL block is reported only.
