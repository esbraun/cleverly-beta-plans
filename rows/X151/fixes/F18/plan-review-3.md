# X151-F18 plan review 3 (narrow: review 2 and the D7 change)

Reviewer: independent Opus plan review, 2026-12-18. Subject: `rows/X151/fixes/F18/plan.md` rev 3
at c5ab1b0b42e, against `plan-review-2.md` and its remediation table, and against library main
(`tests/studies/sparse_arm_support.py`, `sparse_arm_support_laws.py` and `utils/bounds.py`).

**Verdict: REVISE (narrow).** There is one change to make. Every review-2 finding is resolved in
the text, not just claimed. The new D7 is the best option on statistical merits, and its card is
honest. One major remains. D7's witnesses are read only after the registered run, so the plan's
single run is at risk, and the re-ask rule reads the estimate's SD, which is the wrong statistic for
removing a truncation. The remaining findings are small and can be fixed in the same edit.

## A. Review-2 findings: resolved in substance

| review-2 finding | where | verdict |
| --- | --- | --- |
| M1 pair ATT on the wrong arm | 4.3, U3, D9 | resolved (S1 below covers multi-arm ATC) |
| M2 level-set convention | 3 (iii), 4.1, U6, P04 variants | resolved (minor below covers float equality) |
| M3 D7 reason and card | 4.2, 7, U7, D7 | resolved, and changed in direction (section B) |
| M4 P4's event | P4, 4.2, D7 option 2 | resolved |
| M5 rows vs weight | 4.1, U5, U6(b) | resolved: count rows with A = a and w > 0, keep values in weights |
| S1 B against the true g | reads, P1 | resolved (B_g) |
| S2 P0 as a ratio | P0 | resolved |
| S3 U9 | U9 | resolved: balance on each resample |
| S4 the estimator for D2 | P8, stop rules, step 4, D2 | resolved; P8 failing at k_min = 1 drops 1 from the candidates |
| S5 D11 text | 7, D11 | resolved: names the penalty, drops the noise-covariate cause |
| S6 k_min after F5, winner's curse | step 4, step 6 | resolved: a 0.940 margin, a re-read under the final multiplier, and a held-out `[18, 6, ...]` block |
| S7 card wording | D1, D8 | resolved |
| minors | 5, 7, 4.3, U6(c) | resolved: 0.931 per test, 0.37 over 14, 0.34 with the SE/SD gates (checked) |

**Checks of the new material.**
- **Equal-value pooling.**
  - The definition is vdL's (the level sets of the fitted function), and it is the right one.
  - Merging two adjacent blocks gives a value strictly between their values, and adjacent blocks
    have strictly increasing values. So once the initial pooling is done, "re-pool equal values
    after each merge" can never fire. It is harmless, and it is right to keep as a guard.
  - I re-ran review 2's scratch implementation with equal-value pooling. U6(a) gives α* = 100 on
    all 20 treated rows.
  - Reversed input order is handled: stable sort plus tie pooling makes the output
    order-independent.
- **r-row counting for multi-arm ATT.**
  - The ranking by ĝ_r/(ĝ_a + ĝ_r) and the regression of 1(A = r) are correct.
  - ρ* = t_L(r)/N_L gives the weight 1/ρ* − 1 = t_L(a)/t_L(r), and Σ_{r rows in L} of it = t_L(a),
    the ATT balance.
  - The a-only-level-set case in U3 is the right discriminating test.

## B. The new D7 (no clip under `"auto"`; a numeric bound after calibration)

**On the merits this is the best option, and the card is honest.**
- **Why the old auto bound has no job left under calibration.** The auto bound was there to keep
  an extrapolated 1/ĝ under control. Under R1 the weight is N_L/t_L, an inverse frequency counted
  in the data. Its precision depends on t_L, which k_min controls directly, not on the size of ĝ.
- **The other two options have real defects.**
  - Option 2 re-truncates the F18 region in at least 39% of draws.
  - Option 3 bounds nothing, because calibration uses only ranks, and its forced tie can create
    the straddling case.
- **Option 1 also fixes a truncation-bias regime.** With no truncation, the cells whose true g
  sits below the auto bound get an estimate of the untruncated parameter.
- **The card states what option 1 costs.** The ATE-family and ATT 0.025 ceilings stop bounding
  weights, k_min becomes the guard, and the support label's counts remain.

**The witness cells do exercise the old guard.** Most witness cells run at n = 2,000, where the
auto bound is 0.0147, and the ATT bound applies to 1 − g:

| cell | true g | old guard binds? |
| --- | --- | --- |
| `L0.01_*` | 0.01 in the low region | yes, below 0.0147 |
| `S0.01_4` | down to 0.01 | yes |
| `SATT*` (mirror) | 1 − g down to gmin = 0.01-0.03 | yes, against the ATT's 0.025 |

So the witnesses fit the claim.

## Major

**M1. D7's witnesses are read after the registered run, and the re-ask rule reads the wrong
statistic.**
- **When the witnesses are read.** §4.2 and step 7 read the witness cells "before the run is
  recorded", and a failure re-asks D7. By then the registered run has happened, so a failure means
  a second run, which D10 exists to avoid.
- **Which witnesses step 4 covers.** Step 4's development pool covers only the gated witnesses
  (`L0.01_noid`, `SATT0.02_3`, `SATT0.03_3`, `IS_S0.03_3`). It leaves out the reported ones, where
  the guard binds hardest: `S0.01_4`, `SATT0.01_3`, `SATT0.015_3`, `SATT0.02_4` and `L0.01_id`.
- **The re-ask statistic.** The rule re-asks D7 when the estimate's SD rises by more than 5% over
  main. Removing a binding truncation is supposed to trade bias for variance, so a rise in SD
  together with a fall in bias is the intended result, and this rule would fire on it.
- **The comparison is unpaired.** Main's numbers come from different seeds. At R = 2,000 per side
  the SD ratio has a noise SD of about 0.022, so a 5% cut sits about 2.2 noise SDs away and fires
  falsely about 1% of the time per test.
- **Fix:**
  - Add the reported witness cells to D-F18-2's development pool, and its held-out block, at
    R = 600. Apply the D7 rule there, before step 6.
  - Read the rule against the raw-ĝ, auto-truncated replay on the **same draws**. The study already
    carries replay variants, so this is a post-processing step.
  - Fire on coverage below the gate or **MSE** (not SD) up by more than 5%, with the paired SE of
    each statistic stated.
  - Keep the registered run's reading as a reported confirmation, not a re-ask trigger.

## Should-fix

1. **Multi-arm ATC.**
   - §4.3 and D9 say "ATT/ATC" but give the rule for the ATT only (k_min on r rows). For the ATC,
     the weight g_r/g_a falls on arm-a rows, so the count must be on a rows: calibrate 1(A = a) on
     the pair, rank by ĝ_a/(ĝ_a + ĝ_r), and use the weight 1/π* − 1.
   - State the general rule: count the arm whose rows carry the weight.
   - Add the ATC mirror of U3's a-only case.
2. **P4's option-3 reason is wrong on a4.**
   - P4 says options 3 and 1 agree "because D2's raw ĝ sits above the bound". That holds for a1. On
     a4 (`v`-only, cross-fitted), the out-of-fold ĝ in R is t_train/N_train. Its centre is 0.0065
     and its SD is about 0.0012 (about 29 treated rows in 4,480). So some folds fall below 0.00622
     in a large share of draws and get tied by the clip.
   - The tie stays inside R, so the plug-in stays exact or conservative, and the 0.02 agreement may
     still hold.
   - Fix: give that as the reason on a4, and report the share of a4 draws where the clip binds.

## Minor

- **Equal values in floating point.** Pooling "on equal values" needs a definition under weights.
  Compare Σ_L wA·Σ_M w with Σ_M wA·Σ_L w using a relative tolerance (for example 1e-12), or two
  equal weighted means can stay as separate blocks. U6(b)'s "no two adjacent blocks share a value"
  should use the same comparison.
- **U7 wording.** "Permuting the raw values below the bound (ranks kept)" is not a permutation. It
  means a strictly monotone transform of the values below the bound, which must leave α*
  unchanged. Say so.
- **Numeric bound on pair weights.** Say how a numeric `g_bounds` applies to the multi-arm pair
  weight, for example by truncating ρ* (ATT) or π* (ATC) at the lower bound. Otherwise a user's
  bound means something different for multi-arm ATT than for binary.

## Remediation (plan rev 4, 2026-12-18)

| finding | adopted? | plan section changed | note |
| --- | --- | --- | --- |
| M1 witnesses read after the run, on SD, unpaired | adopted | 4.2, step 4 (pool, held-out block), step 7, D6, D7 | the reported witnesses (`S0.01_4`, `SATT0.01_3`, `SATT0.015_3`, `SATT0.02_4`, `L0.01_id`, and the reported ATT cells) join D-F18-2's pool and held-out block at R = 600; read paired against the raw-ĝ auto-truncated replay over the 1,200 draws; fire on coverage below 0.935 and below the replay by more than two paired SEs, or MSE ratio > 1.05 and above 1 by more than two paired SEs; registered reading is confirmation only. D6 rises from 3 + 3 to about 4 + 4 core-hours |
| S1 multi-arm ATC | adopted | 4.3, U3, D9 | general rule stated (count the arm whose rows carry the weight); ATC calibrates 1(A = a) ranked by ĝ_a/(ĝ_a + ĝ_r), weight 1/π* − 1; ATC mirror of the a-only case added |
| S2 P4 on a4 | adopted | P4 | the clip binds on a4 through fold-level out-of-fold ĝ; the tie stays in R, agreement still predicted; share of binding draws reported |
| minor: floating-point equality | adopted | 4.1, U6(b) | relative tolerance 1e-12 on cross-multiplied weighted means |
| minor: U7 wording | adopted | U7 | strictly monotone transform |
| minor: numeric bound on pair weights | adopted | 4.3, U3 | truncates ρ* (ATT) or π* (ATC) at the lower bound |
