# X310 plan rev 6: study design review (2026-12-22)

**Verdict: revise.** 3 blockers, 7 majors, 6 minors. Every blocker and major changes the declaration.

Read-only on both repos. Numbers come from the pilot rows (`/tmp/x310p/full`) and from one new probe:
law S itself, 300 scratch draws x `LTMLE`, `SDR`, `IPSI`, the gated fit plan (k10 x1, k5 x1, k2 x5),
own seeds (`laws.py`, `readS.py`, 91 s). The verdict simulation is `looks.py`: multinomial resampling
of the 300 pilot draws, percentile bootstrap as the plan states it, truth set by rescaling SE_2^2 so
the maximum `excess` is the target (other estimands keep their pilot gap), k5 set to 0, shift as in the
pilot, a passed gate kept, no blow-ups. Its limit is that it cannot produce tails the 300 draws lack.

**Unblinding.** This review has now read `excess` and coverage on law S. The law was already frozen in
the committed plan. It must not be changed because of what follows; record this probe in section 5.1.

## Blockers

### B1. `excess` can be driven down by a few exploding SEs, and then passes a cell that loses calibration
`excess` divides by the mean of SE^2. In law S, `IPSI` at k2:

| estimand | `excess` (SE at 300) | Var(z_2)/Var(z_10) - 1, z = err/SE | coverage k10, k2 | mean SE^2 k2/k10 | largest SE / median |
| --- | --- | --- | --- | --- | --- |
| mean, double | **-0.371** (0.21) | **+0.099** (0.026) | 0.947, 0.940 | 2.0 | 28 |
| double vs natural | **-0.475** (0.28) | **+0.181** (0.035) | 0.940, 0.934 | 2.8 | 38 |

- Two of 1,500 k2 fits cause this (draw 232 split 1: SE 0.85 for a mean that lies in [0, 1]). Dropping
  draw 232 alone moves the second row from -0.48 to -0.21, and z's variance stays at 0.18.
- With the plan's looks, G-v on k2 *passes* this cell in 99.5% of simulations.
- The present law shows the same: `ipsi:cs` has `excess` -0.32 and z-variance +0.17.
- The bias goes the other way for `LTMLE` and `SDR` on S (`excess` 0.27 to 0.52 against z-variance 0.16
  to 0.32), where error and SE grow together. So `excess` misstates coverage in both directions.
- Moving away from r is still right: r_2 on S is 0.56 to 0.74 where z-variance is 0.16 to 0.32, and
  `blip:ad` has r_2 of 0.11 to 0.21 with no loss on either measure. r charges the interval for noise the
  SE already carries. The algebra of section 2 justifies the move without the pilot.

**Fix.** Gate G-v on `excess^z_K = Var(z_K)/Var(z_10) - 1`, z = err/SE per fit, margin 0.04 unchanged
(same Wald formula, since coverage is a statement about z). Report `excess` and the mean and median SE^2
ratios beside it. State in 5.1 that this is a second post-pilot change, why (this table), and that it is
not uniformly easier: `tmle:ad` reads 0.063 against 0.052 (all pilot splits), and `ipsi` on S goes from
pass to fail. In the design test add an SE-inflation control: multiply the SE of 0.2% of k2 fits by 30
in a pair with true z-variance excess 0.10; the gate must still return defect.

### B2. "K sensitivity without under-coverage" is a loophole as written, and it will decide three estimators
On law S the k2 loss is large, so the G-v verdict is nearly settled and the coverage clause alone
separates "no refusal" from "refusal":

| law S | G-v, plan's `excess` | coverage k10 / k2 | paired k2 - k10 (SE) |
| --- | --- | --- | --- |
| ltmle, always | +0.27 | 0.960 / 0.944 | -0.016 (0.008) |
| ltmle, contrast | +0.29 | 0.940 / 0.932 | -0.008 (0.009) |
| sdr, always | +0.52 | 0.953 / 0.946 | -0.007 (0.010) |
| sdr, contrast | +0.49 | 0.960 / 0.942 | -0.018 (0.010) |

- "Passes G1's coverage clause" names no rule. `guide/studies.md` "Red cells" holds two: upper end of
  the interval at or above 0.95 (finite-sample reading), or lower end at or above the 0.92 floor.
- Under the first, the answer depends on when the cell stops, and a G-v defect stops it at look 1.
  P(clause passes) at the measured k2 coverage: `sdr` S contrast (0.942) 0.41 at 2,500 draws, 0.00 at
  10,000; `ltmle` S always (0.944) 0.72 and 0.08; `sdr:ad` contrast (0.939) 0.72 at 1,250 and 0.00 at
  10,000. A bigger defect stops earlier and is *more* likely to escape the refusal.
- Under the second, 0.932 passes in full at 10,000 draws. A true coverage of 0.93 would read as "covers".
- By the plan's own formula an `excess` above 0.04 means coverage below 0.945, so a clause at the 0.005
  budget can never hold together with a G-v defect. The outcome needs its own, wider, declared budget.
- It can also mix cells: a G-v defect in one cell and a coverage miss from an n defect in another
  (`blip:cs` A1 covers 0.883 at k10) reads as K defect and refuses for the wrong reason.

**Fix.**
1. Clause, three-way, per estimand, k2 averaged over its five splits:
   *covers* when the one-sided 99% lower bound of paired cov(k2) - cov(k10) is at least -0.01 **and**
   that of cov(k2) is at least 0.93; *under-covers* when either upper bound is below its limit;
   otherwise *undetermined*. Bootstrap by draw. (-0.01 is the loss at `excess` 0.085; both numbers are
   goal choices to settle before the run.)
2. A cell with a G-v or G-shift defect continues through its looks until this clause resolves. At a true
   loss of 0.005 the paired part needs about 8,000 to 17,000 draws (paired SD 0.11 to 0.17 a draw), so the
   existing R_max suffice for `sdr` and `ltmle`; at a true loss of 0 it
   needs a quarter of that. `ipsi:ad` contrast needs 8,700 of its 12,000.
3. Read the clause in the *same cell* as the defect. *Covers* gives K sensitivity; *under-covers* gives K
   defect; *undetermined* after the last look goes to Eric's card as "not shown to cover", never to K sensitivity.
4. Eric owns refusal against extension. Send him every G-v or G-shift defect, K sensitivity included,
   with the coverage numbers, so this outcome does not take the choice away from him.

### B3. The partition is neither exhaustive nor exclusive
Cases with no outcome or two:
- **k5 defects.** `G-v` includes `excess_5`, so a k5-only defect counts as "a K gate returns defect" for
  the two-fold outcome, and a pass at k2 with a k5 defect cannot be filed. This is live: on S `sdr` reads
  `excess_5` +0.092 (0.039) and `ipsi` +0.055 (0.032). In simulation at those values k5 returns defect in
  82% of `sdr` cells at look 1 and in 100% of `ipsi` cells by look 3. No outcome says what follows, and the
  refusal's first named alternative (5 folds, one split) would then be unmeasured or bad.
- **No deciding cell.** Rev 5's "no arm decides" was removed, but "a cell with more than 1% withheld does
  not decide" can still leave none (S reads 0.9% withheld for `sdr` k2 contrast in my 300 draws, 0.7% in
  the screen: P(share above 1%) is not small).
- **Early stop.** "No blow-up defect" is not the same as pass: at look 1 the blow-up gate cannot pass
  below about 1,900 draws, so a cell stopped by G-v has an undetermined blow-up gate.
- **n defect under a K verdict.** G0 failures are dropped when the outcome is undetermined or K sensitivity.

**Fix.** Read k2 and k5 as two separate three-way verdicts, and declare the outcome as a decision table in
this order: design bug; no deciding cell; k2 blow-up defect or under-coverage (K defect); k2 defect that
covers (K sensitivity); any undetermined; all pass. Then a separate column for calibration at k10 (n defect
yes or no) that every outcome carries, and a separate k5 row: k5 defect means "5 folds" is not named in the
message, that estimator's rows measured at 5 folds go to Eric's card, and the two-fold verdict cannot be
"no defect". Decide the withheld rule on the final read with a tolerance (99% lower bound above 1%), and
if it trips the cell is undetermined, not dropped. Add a design-test enumeration over all gate states that
asserts exactly one outcome each.

## Majors

### M1. Calibration bands (G0, G1): "no defect" is out of reach for most cells, and the ratio is upside down
P(every estimand x K inside [0.93, 1.07] at the 99% interval):

| cell | calibrated, at look 1 / 2 / 3 | predictive from the pilot, look 3: all / k10 only | k10 SD/SE |
| --- | --- | --- | --- |
| tmle:cs | 0.99 / 1.00 / 1.00 | 0.71 / 0.82 | 0.98 |
| tmle:ad | 0.67 / 1.00 / 1.00 | 0.57 / 0.66 | 0.96 |
| ltmle:ad | 0.44 / 1.00 / 1.00 | 0.18 / 0.30 | 0.96, 0.94 |
| sdr:ad | 0.80 / 1.00 / 1.00 | 0.30 / 0.55 | 0.97, 1.01 |
| ipsi:ad | 0.04 / 1.00 / 1.00 | 0.04 / 0.06 | 0.90, 0.96 |
| blip:ad | 0.34 / 1.00 / 1.00 | 0.01 / 0.02 | 0.97, 0.92, 0.94, 0.97, 0.92 |
| blip:cs | 0.72 / 1.00 / 1.00 | 0.03 / 0.12 | 1.09, 1.07, 0.99, 1.03, 1.02 |
| ltmle / sdr / ipsi on S | 0.63 / 0.93 / 0.00 | 0.00 (k2 fails) / 0.72, 0.51, 0.61 | 0.95 to 1.03 |

- `ipsi` and `blip` therefore end in "n defect" almost surely, and for the `ad` cells the departure is
  conservative (k10 coverage 0.942 to 0.965). The rows would lose n = 500 for an interval that covers.
- The plan's and pilot's ratio is error SD over SE. The repo's is mean SE over SD
  (`tests/studies/blip_projection_properties.py:680`, `_learner_assessment_families_rules.py:169`), and the
  red-cell rule's conservative side is "above 1". Copied as is, `ipsi:ad`'s 0.90 reads as anti-conservative.
- In the repo's orientation `ipsi:ad` is about 1.12 [1.00, 1.26] and the worst `blip:ad` about 1.09.
- A cell stopped at look 1 is read at a size where even a calibrated cell fails (0.04 to 0.80).

**Fix.** Use SE/SD. Declare the guide's conservative reading for all calibration cells alike (it requires a
pilot diagnosis first, so do that diagnosis for `ipsi:ad` and `blip:ad` with `blip:cs` A1), with the designed
chance of each reading. Say that a conservative k10 is no "n defect". Read G0 and G1 only at 2,400 draws or
more, topping up a cell that stopped before. Do not move the band.

### M2. `tmle:ad` is likelier to miss "no defect" on G-shift than on G-v
Pilot shift -0.095 (SE 0.016 at 300). Predictive at 20,000 draws: P(pass) 0.51, P(defect) 0.27, P(undetermined)
0.22; at 5,000: 0.39 and 0.19. In the look simulation at the pilot's shift the cell passes in 50% of runs even
with a true `excess` of 0. The sizing table counts G-v only and calls this 0.95.
**Fix.** Keep the margin (moving it now would be tuning). Put this probability in the sizing section and in
the family simulation. A G-shift defect goes through B2's clause: a 0.1 SE shift costs about 0.001 of coverage,
so it should end in K sensitivity and not in a refusal.

### M3. The `cs` sizing row does not cover law S
Its SEs (0.017 to 0.052) come from `tmle:cs` and `blip:cs`. On S the SE of `excess_2` at 300 draws is 0.06 to
0.10, and 0.21 to 0.28 for `ipsi` (z-variance: 0.026 to 0.059). At 40,000 draws and half margin, `ipsi` under
`excess` would need near 1,000,000. `excess_5` has SE 0.11 for `ltmle` from one k5 fit (draw 245).
**Fix.** After B1, size S from z-variance: SE 0.06 needs about 45,000 draws at a true 0.02, so use 48,000 (S
costs about 0.5 CPU-s a draw: a few CPU-hours). Take SEs from this probe or a larger scratch pilot.

### M4. The bootstrap at level 0.001: percentile bounds are too liberal on the defect side
True `excess` 0.04 for the worst estimand, 6,000 simulations at the look 1 size:

| cell, draws | level | false defect, percentile | false defect, normal bound with bootstrap SE | false pass, percentile |
| --- | --- | --- | --- | --- |
| sdr:ad, 2,000 | 0.001 | 0.0025 | 0.0010 | 0.0000 |
| ltmle:ad, 1,250 | 0.001 | 0.0037 | 0.0007 | 0.0000 |
| tmle:ad, 1,250 | 0.001 | 0.0012 | 0.0007 | 0.0007 |
| the same three | 0.008 | 0.0113, 0.0115, 0.0098 | 0.0060, 0.0072, 0.0067 | at most 0.0058 |

The pass side is valid (the bootstrap maximum is biased up). The defect side runs at up to 3.7 times its level.
Resamples: the Monte Carlo SD of a 0.001 quantile is 0.21 SE units at B = 2,000, 0.09 at 10,000, 0.04 at 50,000.
The pilot draws cannot test tails rarer than 1 in 300; S shows 1-in-750 events that matter.
**Fix.** Declare: defect bound = estimate - z x bootstrap SE on the log ratio, per estimand; pass bound =
percentile of the maximum at B = 50,000 (cheap: resample draw-level means), both with a fixed seed. The design
test checks both levels on a law with rare extreme SEs.

### M5. The constructed G-v controls do not test the gate
The pseudo-splits are added to k10 s0 itself, so k2 and k10 errors are almost perfectly correlated. At 2,000
draws the control's `excess` has SE 0.003 (at 0.02) and 0.006 to 0.007 (at 0.08), against 0.014 to 0.026 for the
real gate on `tmle:ad`, `blip:cs` and S. Power is about 1 by construction and says nothing about the gate at
real noise. The G-shift control adds a constant, so its power is trivially 1 too. No control covers `SDR` or
`IPSI`, the two with the largest effects.
**Fix.** Build the pseudo-k2 from the *k10 s1* fit (or from another draw of the same cell for a lower bound on
correlation), inflate its SE as measured, and size it at the real SE: at SE 0.014 to 0.026 a 0.08 control needs
about 3,900 to 13,300 draws (level 0.01, power 0.95). Add one real-fit can-fail control: the present finite law `sdr:cs` (z-variance +0.25
and +0.38 in the pilot), read on reported SEs. The A/A pair must *pass* G-v, not merely avoid a defect, at a
size giving power 0.95.

### M6. The smallest-fold-count rule can license two folds with the wrong cell
An at-least-K reading transfers evidence upward only. A row's cells carry different claims (calibration, rate,
comparator parity). If one ran at 2 folds and the calibration cell at 10, the smallest gives a floor of 2
although two-fold calibration was never measured. `T03.binary` ({2, 10}) and `T59...bootstrap` ({2, 3, 5}) mix counts
in `fold-counts.md`. The plan's reason, "an at-least reading needs the floor", argues for the opposite end.
**Fix.** Per claim, take the smallest realized count among the passing cells that carry *that* claim; the row
takes the **largest** of these over the claims its label makes (at least: the interval calibration cells). Use
the count realized in at least 99% of a cell's fits, not the minimum over draws. I did not trace which claim
each `T03.binary` cell carries; the declaration branch must.
Also state what a refusal does to rows whose own passing evidence is at 2 to 4 folds (`T04`, `T03.binary`, `T59`,
`T-point-shift-learned-density`, `G48`, `G49`, `G50`): `T59`'s two folds are a cap the user did not choose, so a
`TMLE` refusal would remove a supported row's only configuration.

### M7. What r caught and nothing now reports as a consequence
Two harms go uncaught by any gate. *Seed dependence:* r_2 of 0.6 to 0.74 on S and 0.28 on `sdr:ad` means two seeds
on the same data differ by an SD of about 1.1 to 1.2 SE on S and 0.75 SE on `sdr:ad`. *Efficiency:* k2's error variance is 13% to 29% above k10's
in the pilot's `tmle`, `ltmle`, `sdr` and `ipsi` contrast `ad` cells. Neither breaks validity, so no refusal follows, but "no defect"
extends a row to a fit whose answer moves by an SE with the seed.
**Fix.** Keep them ungated, and require every extended row's limits (and the user guide passage on fold counts) to
state r_2 and the variance ratio with the recommendation of 10 folds or repeats.

## Minors

1. **Gate state across looks.** The plan does not say whether a gate that passed at look 1 stays passed. State that
   verdicts are kept (Bonferroni over looks covers it).
2. **Defect multiplicity.** Bonferroni covers looks and Holm covers estimands within G-v, not the gates of a cell or
   the ten cells. State the bound: about 0.01 per gate, so up to about 0.05 a cell when several gates sit at
   their margins. G-shift needs its own estimand correction on the defect side.
3. **Run order.** The three S cells cost under 11 CPU-hours each and will probably decide `LTMLE`, `SDR` and `IPSI`.
   Their `ad` cells are 1,837 of the 2,905 worst-case CPU-hours. Run all `cs` cells first, and declare that an
   `ad` cell of an estimator already in K defect stops at look 2 (its coverage is still reported).
4. **Blow-up clause** reads k2 s0 only and uses no other split. Average the indicator over the five splits; the bound then
   comes from the bootstrap or a cluster score interval. No |z| > 5 occurred outside `blip:cs` A1.
5. **Fold ordering** tests `excess_5 > excess_2`, though the reading it protects is also k10 against k5. Name the
   estimand rule (any, with Holm) and use the B1 quantity.
6. **Deciding rule.** The k10 bias criterion is sound (all five `ad` cells inside 0.133 SE), but it was applied to the
   pilot after B failed. Say so beside "frozen here", and report the same reading on the gated draws.

## The questions asked

1. **`excess`.** Replacing r is defensible on theory. `excess` is not the right replacement (B1); z-variance is.
2. **Looks.** Error control on the pass side holds. G-v verdicts by simulation (400 runs a row, 200 for the last two cells):

| cell | 0 | 0.02 | 0.04 | 0.08 | pilot value |
| --- | --- | --- | --- | --- | --- |
| sdr:ad | pass 1.00 (90% at look 2) | pass 0.998 (71% at look 3) | undetermined 0.99, defect 0.008, pass 0.002 | defect 1.00 (28 / 69 / 4% by look) | defect 1.00, look 1 |
| ltmle:ad | pass 1.00 | pass 0.985 | undetermined 0.98, defect 0.008, pass 0.010 | defect 1.00 (16 / 75 / 9%) | defect 1.00 (7 / 49 / 44%) |
| tmle:ad, G-v only | pass 1.00 | pass 0.978 | undetermined 0.995 | defect 1.00 (20 / 71 / 9%) | pass 0.78, undetermined 0.22 |
| tmle:ad, whole cell | pass 0.50 | pass 0.54 | undetermined 1.00 | defect 1.00 | pass 0.41, undetermined 0.60 |
| ipsi:ad | - | pass 1.00 | undetermined 0.98, pass 0.02 | - | defect 1.00 (62 / 39%) |
| blip:ad | - | pass 0.995 | undetermined 1.00 | - | pass 1.00 |

   At a true 0.03 on both estimands: pass 0.33 (`sdr:ad`), 0.21 (`ltmle:ad`), the rest undetermined. A true `excess`
   between about 0.03 and 0.05 is a designed "undetermined" after the full cost. That is acceptable if declared.
   Pilot values are maxima over estimands and will shrink on new draws.
3. **Partition.** See B2 and B3.
4. **Law S is not too easy.** Expected rows in the smallest outcome cell are 13 at 450 training rows and 7.2 at 250
   (present law 2.6 and 1.5); empty cells are rare (0.002 expected of 16 at 250) but about 0.6 cells have under five
   rows. Confounding is weak: unadjusted contrast 0.126 against a truth of 0.1375 (present law 0.134 against
   0.156), so say that S tests split noise and sparse cells more than confounding. The remainder is not zero: SD 0.25 to
   0.27 SE at k10 and 0.40 to 0.45 at k2 for `ltmle` and `sdr`. It shows K effects clearly (B2's table). Keep it.
5. **Sizing.** R_max meets 0.95 at a true 0.02 for G-v alone in every `ad` cell. Family "no defect" probability is
   governed by M1 and M2, not by G-v.
6. **Row rule.** See M6.

## Checked and fine

The Newcombe claim (zero discordant pairs pass from about 1,900 draws at level 0.001: upper bound 0.0050). The
fit allocation. The S truths by separate enumeration (always 0.625, contrast 0.1375; `IPSI` 0.54369 and 0.02044; my code reproduces the
present law's published truths). The screen's withheld shares (S: at most 0.9% in 300 draws).
Section 7's linear-remainder and nuisance-standard checks raise nothing: no new interval, and no gate reads a learner.

## Per-cell table

| gated cell | P(G-v pass at true 0.02) | P(calibration if calibrated, look 3) | control in this cell | smallest support |
| --- | --- | --- | --- | --- |
| tmle:cs | not simulated; 40,000 draws is about 12 x the need | 1.00 | yes | not a cell law |
| ltmle:cs (S) | undersized (M3) | 1.00 | yes | 7.2 expected at 250 |
| sdr:cs (S) | undersized (M3) | 1.00 | none (M5) | 7.2 |
| ipsi:cs (S) | gate invalid (B1) | 0.99 | none (M5) | 7.2 |
| blip:cs | not simulated; about 33,000 needed of 40,000 | 1.00 | yes | not computed |
| tmle:ad | 0.98 (whole cell 0.54) | 1.00 | yes | not a cell law |
| ltmle:ad | 0.985 | 1.00 | none | not a cell law |
| sdr:ad | 0.998 | 1.00 | none | not a cell law |
| ipsi:ad | 1.00 | 1.00 | none | not a cell law |
| blip:ad | 0.995 | 1.00 | none | not a cell law |

Scripts and data: `/tmp/x310rev6/{laws,readS,out,support,looks,level,cal,z,probe1}.py`, `law_0.4_0.4.csv.gz`.
