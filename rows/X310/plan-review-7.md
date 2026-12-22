# X310 plan rev 7: narrow repeat design review (2026-12-22)

**Verdict: revise.** 0 blockers, 3 majors, 6 minors. All three majors are text fixes to the outcome section. No
margin, law, draw count or gate statistic needs to change.

Read-only on both repos. Numbers resample the 300 pilot draws a cell (`/tmp/x310p/full`) and the 300 law S
probe draws. The law S A/A noise needed one new fit (k10 s1 on the probe's own draws, no k2 or k5 read; 26 s).
Limit: resampling cannot produce tails rarer than about 1 in 300.

## Majors

### M1. The calibration reading has no outcome for its most likely states, and calls a K effect an "n defect"
The reading has three states: calibrated, conservative, and anti-conservative miss (which is an n defect).

*(a) SE ratio wholly above 1.07.* It is not calibrated, not conservative (the guide needs the lower end at or
below 1.07) and not anti-conservative. The guide calls it a defect suspect; the plan files it nowhere.
Predictive chance that some k10 estimand lands there at R_max:

| cell | k10 SE/SD in the pilot | conservative | wholly above 1.07 | below the band |
| --- | --- | --- | --- | --- |
| ipsi:ad (10,000) | 1.12, 1.04 | 0.44 | **0.75** | 0.01 |
| blip:ad (24,000) | 1.03, 1.09, 1.06, 1.03, 1.09 | 0.66 | **0.87** | 0.04 |
| ltmle:ad (16,000) | 1.03, 1.06 | 0.41 | **0.36** | 0.01 |
| sdr:cs on S (48,000) | 1.02, 1.05 | 0.22 | **0.32** | 0.02 |

(Columns count "any estimand", so they can sum above 1.) If the diagnosis does not license the conservative
reading, the conservative column has no outcome either. An interval that contains 1 but crosses 1.07 is a
further unfiled state, though rare (0.06 for `ipsi:ad` at 2,500 draws, about 0 elsewhere).

*(b) k2 miss with a calibrated k10.* On law S the k2 ratios are 0.85, 0.85 (`LTMLE`) and 0.80, 0.85 (`SDR`), so
G1 misses with probability about 1.00, while k10 misses with 0.24 and 0.02. The plan files this as an *n defect*
and sends it to the red-cell table, on top of outcome line 2. It is the K effect the gates already report.

*(c) `blip:cs` coverage.* A1 covers 0.924 at k10 on the 700 new draws with an SE ratio near 1. At the first look
(12,000 draws) its 99% interval is about [0.918, 0.930]. Its upper end is below 0.95, so the guide does not allow
"finite-sample red", which is where the plan sends it. "The coverage clauses of Red cells" also names two rules
(upper end at or above 0.95; lower end at or above 0.92) without saying which one a *calibrated* reading uses.

**Fix.** Read each estimand x K and take the worst, as a declared first-match table:
1. interval inside [0.93, 1.07] and coverage clause met: *calibrated*. Name the clause (suggested: lower end at
   or above 0.92 and upper end at or above 0.95);
2. the conservative reading, if declared: *conservative*;
3. any other miss with the SE ratio's upper end above 1.07, coverage at or above the floor: *over-conservative*.
   Diagnosed; line 6 extends the rows at their own registered n; not an n defect;
4. everything else at **k10**: *n defect*, as now. State that `blip:cs` A1 is expected here, and that its owner
   row rests on the 500 / 1,000 / 2,000 draws diagnosis, not on the finite-sample-red clause. That is an exception
   to `guide/studies.md`, so either get it agreed before the run or have the row stay at its registered n with no
   owner-row claim;
5. a miss at k2 or k5 where k10 has none: *K effect*, reported beside the gates, never an n defect. On line 6 the
   rows then extend at their own registered n.

Put these states in the enumeration test, and state the chance of each per cell, which the guide requires of any
declaration that uses the conservative reading.

### M2. The k5 reading has no undetermined state, and the withheld rule conflicts with line 2
*k5.* The plan says what a k5 defect does and nothing about k5 undetermined, though it claims exactly one outcome
per state. Two routes reach it:
- Line 6 with k5 undetermined: 0.01 to 0.03 of runs at a true 0.02 for both K (`blip:cs` 0.028, `blip:ad`
  0.022, `tmle:ad` 0.015). As written the rows then extend to at-least-2, which covers five folds.
- The run-order stop. An adaptive cell stopped at its first look usually has no k5 verdict. Chance that k5 passes
  at the first look (level 0.002):

| cell, draws | true k5 excess^z 0 | 0.01 | 0.02 |
| --- | --- | --- | --- |
| ltmle:ad, 4,000 | 0.95 | 0.60 | 0.12 |
| sdr:ad, 5,000 | 0.99 | 0.81 | 0.24 |
| ipsi:ad, 2,500 | 1.00 | 0.95 | 0.53 |

  The refusal may name "only alternatives this study measured clean", yet its text hard-codes `n_folds >= 5`. So
  the stop can remove the refusal's main alternative. `SDR` on S already reads a k5 *defect* in all simulated
  runs at the probe's value (+0.087), so this affects the real message.

*Withheld.* Section 5 says a cell above 1% withheld "is undetermined"; line 2 or 4 fires on the same cell's G-v
defect. Two outcomes. It is live for `sdr:cs`: k2 withheld 0.87% on the probe (clustered SE 0.25%), 0.7% in the
screen; the probe alone puts 0.25 on a true share above 1.05%, which 48,000 draws would resolve. It would turn an
almost certain line 2 into line 5, "no refusal". The rule also reads "any compared K", so a k5 share voids k2.

**Fix.**
- k5 undetermined: the message does not name five folds (it names ten, and repeats if k2_r11 is clean), line 6
  becomes line 5, and five-fold rows stay as they are with no card. Make the refusal text a template.
- Either accept that for stopped cells and say so, or let a stopped cell continue k10 and k5 alone until k5
  resolves (for `sdr:ad` about 60% of the full cost a draw).
- Withheld: a share above 1% at K turns a *pass* at that K into undetermined and never cancels a defect. The card
  states the share. Read it per K (k10 counts for both).
- Add k5 {pass, defect, undetermined}, withheld {yes, no} and "stopped at look 1" to the enumeration test.

The rest of the table holds. Lines 2 to 6 are exclusive by order and exhaustive over the k2 gates and the clause,
including a stopped adaptive cell (its estimator is already on line 2, which no other cell can undo).

### M3. The per-claim fold rule and outcome line 6 contradict each other
The new rule gives a row the *largest* over its claims, "so no claim is licensed below where it was measured".
Line 6 extends "the rows" to `single_split_folds >= 2` on this study's pointwise calibration alone. Under the
rule, a row with any other claim measured at 5 or 10 keeps that floor and line 6 changes nothing; under line 6,
those claims are licensed at 2 unmeasured. Examples: `G02` carries the full-refit bootstrap (`boot_crossfit`) at
5 folds, and `T02.binary` cites `default-simultaneous-bands` at 10. X310 fits neither a bootstrap nor a band.

**Fix.** Say what line 6 extends: the pointwise Wald or t interval claim only. Since a key holds the interval
kind, split it there: keys with the kind this study read go to at-least-2; bootstrap and simultaneous-band kinds
keep the count they were measured at. If a row mixes kinds, the axis value is per kind, or the row is split. List
the rows affected in the declaration-time enumeration.

## Minors

1. **Pseudo-split control is under-specified.** "The pilot's standardized k2 deviations" do not exist for law S:
   the pilot never ran it. Name the probe rows for `ltmle:cs`, `sdr:cs`, `ipsi:cs`. State five pseudo-splits a
   draw, one deviation vector drawn whole across estimands and independently of the draw, and the scale: SD =
   sqrt(0.08 x Var(z_10)) times that fit's SE. Built this way the realized excess is 0.076 to 0.083.
2. **`sdr:cs` present-law control.** By the withheld rule this cell (23% of k10 and 55% to 58% of k2 fits
   withheld) is undetermined, so "must return defect" needs the words "on the G-v statistic". Define its draws:
   k10 s0 reports and at least one k2 split reports. That keeps 70%, about 9,850 of 14,000.
3. **`tmle:ad` controls are oversized.** The A/A pair needs 2,650 draws, not 14,000. With five pseudo-splits, 4,000
   draws give about 0.98 for the 0.08 control and cost about 29 CPU-hours instead of 100.
4. **Clause limit on absolute coverage can still fire for an n reason.** cov(k2) below 0.93 reads *under-covers*
   even when k10 is equally low (`blip:cs` A1, 0.924 at k10). A G-v or G-shift defect there is unlikely (excess^z
   -0.11), so this rarely matters. Fix: a miss of the 0.93 part alone, with the paired part *covers*, goes to line 3.
5. **Line 4 leaves Eric no measured alternative.** k2_r11 runs only on lines 2 and 3, but Eric may refuse on line
   4 too. Say it runs after the card if Eric chooses refusal there.
6. **"Realized in at least 99% of its fits"** is undefined for a cell whose fits mix counts. Fallback: the smallest
   K such that at least 99% of its fits realized K or fewer.

## Judged questions

**1. Outcome table.** k2 lines are sound. The k5, withheld and calibration parts are not yet exhaustive or
exclusive (M1, M2).

**2. Two looks with the clause.** Error control holds. Verdicts are kept, each look spends its own Bonferroni share,
and continuing for the clause only gives still-open gates the second look they were already allotted. At a true
0.04, false G-v defects ran at 0.008 to 0.012 and false passes at 0 (400 runs each). Whole-cell simulation at the
pilot or probe values, 400 runs:

| cell | outcome line | clause | stops at look 1 |
| --- | --- | --- | --- |
| sdr:ad | 4: 0.55, 3: 0.45 | covers 0.55, unresolved 0.45 | 0.01 |
| ipsi:ad | 2: 1.00 | under-covers 1.00 | 0.72 |
| ltmle:cs on S | 2: 1.00 | under-covers 1.00 | 0.94 |
| sdr:cs on S | 2: 1.00 | under-covers 1.00 | 0.98 |
| ipsi:cs on S | 4: 0.98, 3: 0.02 | covers 0.98 | 0.09 |
| tmle:ad | 5: 0.985 | - | 0 |
| ltmle:ad | 5: 0.945, 6: 0.055 | - | 0 |
| blip:ad | 5: 0.76, 6: 0.24 | - | 0 |
| tmle:cs, blip:cs | 6: 1.00 | - | 1.00, 0.95 |

These take the pilot's values as the truth. Its coverage differences have SE 0.007 to 0.010, so the clause column
shows how the rule behaves and does not predict the result.

Clause error and resolution, by true loss (the same for every estimand, k10 at 0.95), by R_max:

| cell | 0 to 0.0025 | 0.005 | 0.0075 | 0.010 | 0.0125 | 0.015 |
| --- | --- | --- | --- | --- | --- | --- |
| sdr:ad | covers 1.00 | covers 0.98 | covers 0.36, else unresolved | wrong covers 0.000; under 0.010 | under 0.77 | under 1.00 |
| ipsi:ad | 1.00 | 0.97 | 0.33 | 0.000; 0.009 | 0.80 | 1.00 |
| tmle:ad | 1.00 | 0.92 | 0.32 | 0.009; 0.010 | 0.32 | 0.92 |
| blip:ad | 1.00 | 0.995 | 0.24 | 0.000; 0.010 | 0.99 | 1.00 |
| ltmle, sdr, ipsi on S | 1.00 | 1.00 | 0.81, 0.69, 0.92 | 0.000; 0.010 | 0.96, 0.91, 0.995 | 1.00 |

Acceptable. Both error rates stay at or below 0.01, and only losses of about 0.0075 to 0.0125 stay unresolved.
Line 3 handles those, and every such case reaches Eric anyway.

**3. Controls.** Every control reaches 0.95 at 14,000 draws:

| cell | SE of the A/A log ratio at 14,000 | A/A passes G-v | 0.08 returns defect | 0.08, one pseudo-split |
| --- | --- | --- | --- | --- |
| tmle:cs | 0.0016 | 1.00 | 1.00 | 1.00 |
| tmle:ad | 0.0043 | 1.00 | 1.00 | 1.00 |
| ltmle:cs (S) | 0.0040, 0.0034 | 1.00 | 1.00 | 1.00 |
| sdr:cs (S) | 0.0038, 0.0037 | 1.00 | 1.00 | 1.00 |
| ipsi:cs (S) | 0.0020, 0.0030 | 1.00 | 1.00 | 1.00 |
| blip:cs | 0.0049 to 0.0062 | 1.00 | 1.00 | 1.00 |

- 0.95 needs an SE of 0.0099 or less, so the A/A noise of two k10 splits leaves room everywhere.
- *0.10 with SE x 30 on 0.2% of fits:* power 1.00 on `tmle:cs` and `ipsi:cs` (true excess^z 0.098 to 0.100). It
  targets the right failure: mean SE^2 rises about 2.8 times, so rev 6's `excess` would read about -0.6 and pass.
- *`sdr:cs`, present law:* 211 of 300 pilot draws usable, excess^z +0.20 (0.076) and +0.27 (0.088). Predictive power
  0.985 at 14,000, counting the pilot's own error. It is 1.00 if the truth is one pilot SE lower and 0.14 at two
  SE lower. More draws barely help (0.99 at 30,000).
- *Shift and blow-up controls:* power about 1 by arithmetic (0.15 against 0.1 with an SE near 0.003; 2% against a
  0.5% margin).

**4. Sizing and the fold rule.** Whole-cell chance that G-v on k2 passes with *every* estimand at a true 0.02 for
both k2 and k5: `tmle:ad` 0.965, `ltmle:ad` 0.985, `sdr:ad` 0.98, `ipsi:ad` 0.995, `blip:ad` 0.978, `blip:cs`
0.962, law S 0.99 to 1.00. All meet 0.95. The cost sums check (579, 2,311 and 1,328 CPU-hours). The `tmle:ad`
G-shift chance is disclosed correctly; it holds that cell's line 6 to 0.42 at a true 0.02. The fold rule is right
for existing rows and conflicts with line 6 (M3).

*Worth knowing, not a finding:* at the pilot's values `TMLE`, `LTMLE` and `BlipProjection` `ad` most likely end
undetermined after both looks (up to 1,350 CPU-hours). The plan declares this for true values of 0.03 to 0.05.

## Each finding of review 6

| finding | state |
| --- | --- |
| B1 gate on Var(z) | fixed; the inflation control is in |
| B2 coverage clause | fixed (minor 4 remains) |
| B3 partition | k2 fixed; k5 undetermined and withheld open (M2) |
| M1 calibration | orientation, minimum draws and diagnosis fixed; states open (M1) |
| M2 `tmle:ad` shift | fixed |
| M3 law S sizing | fixed |
| M4 bootstrap bounds | fixed |
| M5 controls | fixed (minors 1 to 3) |
| M6 fold rule | fixed for existing rows; conflicts with line 6 (M3) |
| M7 seed dependence, efficiency | fixed |
| minors 1 to 6 | fixed |

Scripts: `/tmp/x310rev7/{desc,aaS,ctl,looks7,more,last}.py`; `S_k10s1.csv`.
