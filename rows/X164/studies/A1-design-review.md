# X164 A1 design review (plan rev 2, plans commit c2d28f81)

**Verdict: queue after fixes.** There are 3 blockers, 6 should-fix findings and 4 nits. Blocker 3
is a change to the reader alone. Blockers 1 and 2 change the declaration: B2 adds one cheap cell,
about 2.5 core-hours at n = 2,000. The run itself (the 2k/8k/32k ladder, the seeds and R) is sound.
Without the fixes, though, its most likely outcome (G2 fails) would be routed as a defect
candidate that the run cannot localise. A rerun would then be needed, and the W reading would
file a finding on a measurement artefact.

Probes and scripts, all small, are in /tmp/x164/review: `pilot_summary.py` and `pilot_h.py` (pilot
re-reads), `truth_exact.py` (independent truth), `cells.py` (follower and Kish cells),
`passprob.py` (gate pass probabilities), `probe_warn.py` (2 fits, warning text), and `dense.py`
plus `dense_fit.py` (proposed control law, 2 fits).

## Gated cells

"Correct" means coverage 0.95 and SE ratio 1, using the pilot dispersion (kurtosis 0.16; the
relative SD of the SE across replicates is 0.03 at 32k).

| cell | P(pass), correct estimator | P(pass) on plausible non-ideal truths | control power | smallest per-fit cell |
| --- | --- | --- | --- | --- |
| G1, n=2k in-sample h5, 6 estimands (no false alarm) | 1 - 1.7e-4 per cell; family 0.999 | detects true 0.92 w.p. 0.9992 | truth-shift control: about 1 on a nominal baseline; **vacuous on the real baseline** (G1 already fires; pilot 0.815) | never@t=5: 46 followers (18 with Y5=0); weight-Kish 27; fit IC-Kish 15. Cross-fit: 9.3 per validation fold (3.6 with Y5=0), 37 per training fold |
| G2 coverage, n=32k, 6 estimands | 1 - 1.7e-5 per cell | true 0.94: 0.913; 0.935: 0.52; 0.925: 0.008; **0.917 (sparsity extrapolated from the pilot): 0.000** | shrink control: about 1 on a calibrated baseline; **vacuous on the real baseline** (pilot G2 already false) | never@t=5: 744 followers; IC-Kish 257 (always@t=5: 156) |
| G2 SE band, n=32k, 6 estimands | 1.000 per cell (k=0.16), 0.997 (k=1) | ratio 0.97: 0.85; 0.96: 0.63; **1.03: 0.79; 1.04: 0.46**; 1.05: 0.19 | as above | as above |
| Family, any false red under a correct estimator | about 1e-3 (G1) and about 1e-4 (G2) | under a 3% conservative IC, 0.2 to 0.5 (6 cells, about 3 effectively independent: SDR and LTMLE agree to 3 digits) | n/a | n/a |

Truths: exact Gauss-Hermite recursion (`truth_exact.py`) against `_law5.truth()` on two seeds. The
largest gap is 9e-5 (never@t=4); at h5 the gaps are 1.8e-5 (always), 5e-5 (never) and 7e-5
(contrast). The level SE at 32k is about 0.012 to 0.022, so the truths are adequate. Positivity:
the clip never binds (accepted). The smallest followers cell is P(<20 never-followers through
t=5 at n=2k) = 4e-6. The pilot had no refusals.

## Blockers

**B1. W measures where the warning text was truncated, not whether the fit warned.**
`a1_driver.py:62-73` sets `warned = name in sparse`, a substring search of the message.
`warn_sparse_influence` (cleverly `src/cleverly/inference/sparse.py:517-522`) writes only the
first five flagged rows, followed by "and N more". The fit reports 15 estimands, and the h5
contrast comes last in report order. Probe (`probe_warn.py`, seed 291000, n=2k): 6 rows are
flagged, the contrast among them, but the message ends "...; and 1 more" and does not name it.
Seed 291001 has 5 rows flagged and names the contrast. In the pilot, `over_threshold` (the fit's
own flag) is **1.00 for the contrast at 2k**, yet `warned` reads 0.11. The same truncation
explains never@t=5 reading 0.90 when its flag rate is 1.00. Under the declared routing (contrast
warned in under half of fits, so file X164-F5), the run would file a finding on this artefact.
- Fix: count a row as warned when a SparseInfluenceWarning was raised and the row is flagged
  (`over_threshold`, which the pilot already records, so the reader can be fixed without
  touching the driver). Restate W as the coverage of *unflagged* fits per rung and estimand,
  with a by-code rule. For example: F5 when unflagged-fit coverage is <= 0.935 on at least 500
  unflagged fits. This is the real "under-covers without its warning" question. At 2k every
  short cell is flagged in 100% of fits, so nothing is unflagged there. At 32k nothing is
  flagged (median relative SD 0.06, below the threshold of 0.125) and coverage reads 0.915 to
  0.93. If W fires, it will fire at 32k, not on the 2k contrast.
- Changes the declaration (W and routing). The driver is unchanged.

**B2. The routing cannot separate sparsity from a defect, and G2 fails under either one.** This
answers (a).
- Under the plan's own leading hypothesis, extrapolating the pilot's never deficit from 2k to
  32k at the observed rate (IC-Kish 15 to 257) predicts 32k coverage of about 0.917. G2 then
  fails with probability about 1. Row 4 would report "defect candidate, major" whatever the
  cause, and its localisation (C, the 8k trend, h1-4) has no declared rule and no cell where
  sparsity is absent. A second run would be needed.
- The pilot already strains the plan's stated mechanism (in-sample own-observation optimism,
  which cross-fitting removes):
  - The cross-fitted SE ratio barely moves: 0.855 at 2k to 0.898 at 32k (never), against a 19x
    rise in IC-Kish. A 1/n_eff own-observation term would predict about 0.99.
  - At 32k, cross-fit equals in-sample (√n·SE 3.49 against 3.43; √n·sd(psi) 3.89 against 3.87).
  - The in-sample deficit 1 - ratio shrinks 2.8x for 16x n (0.32 to 0.115). That is slower
    than n^-1/2 (4x) and far slower than 1/n (16x).
  - All of this is within the 200-draw noise (the ratio has an SD of about 0.07 at R=200; h2 at
    32k reads 1.11 to 1.14). It still means the declared run is likely to land on the ambiguous
    case.
- The plan's "effective count about 430" (lines 37-38 and 132) is the weight-Kish
  (`cells.py`: 434). The fit's own IC-Kish at 32k is 257 for never and 156 for always, and by
  that measure always@t=5 is the sparser level.
- A 32k reading alone is therefore not enough to call a defect. Smallest fix, ~2.5 core-hours:
  add a **dense control law** on the same reduction, horizon and misspecified outcome
  regressions. Use `_law5` with treatment intercept +1.8 and no clip (g in [0.58, 0.99]; it
  binds nowhere), regimen `{"always": 1}` only, at n = 2,000 and R = 3,000 on a new seed stream,
  both arms and both estimators.
  - `dense.py`: always-follow share 0.45, weight-Kish 890 at n=2k. `dense_fit.py` (2 fits):
    library IC-Kish 383 to 384 and relative SD 0.046 for always@t=5. That is denser than the
    main law at 32k.
  - Gate it as G3: coverage >= 0.935 and the SE ratio interval inside the band.
  - Route: G2 fails and G3 passes means slow, sparsity-driven calibration (plus the B1 W
    reading at 32k). G2 and G3 both fail means a defect in the h5 reduction or variance,
    already localised.
- Also declare a trend rule over 2k/8k/32k for both arms. For example: deficit ratio
  δ(8k)/δ(32k) >= 1.5 is consistent with sparsity; <= 1.15 is a plateau. This catches a defect
  that scales with weight variance, which a dense law cannot see. Add cross-fit 32k to the G2
  reading, since a cross-fit shortfall at 32k rules out the own-observation explanation.
  Optionally pre-declare a conditional 128k in-sample rung for an inconclusive trend.
- Changes the declaration: new cell, seeds, gate and routing rows.

**B3. Both detection controls are vacuous on the baseline the run will most likely produce.**
`a1_read.py:245` tests absolute states (`not G2` after shrinking, `G1` after the shift), not
flips. On the pilot, G2 was already false and G1 already true, so the "both flip" in plan line
72 proved nothing. The same will hold on the run (G1 fires with probability about 1).
- Fix (reader only): build a calibrated baseline per cell (scale `se` by sd(psi)/mean(se) and
  rebuild the Wald interval on the reported scale). Require that baseline to pass G2 and not
  fire G1, then apply the 0.85 shrink and the 1-SE shift and require each gate to flip. On a
  calibrated baseline both flip with probability about 1 (ratio 0.85 gives a CI of about
  [0.825, 0.875]; the shift drops coverage to about 0.83). Consider a 0.95 shrink as a
  sensitivity control as well: the gate's real job is 0.92 against 0.95.
- Changes the declared control definition. No rerun is needed.

## Should-fix

- **S1. The SE-band pass probability is fair only at a true ratio of exactly 1.** This answers
  (b). The simulation (`a1_design.py:294-319`) is correct for that point: the SE noise level
  hardly matters, because sd(psi) dominates the ratio's spread, and the kurtosis is taken from
  the pilot. At R=4,000, however, the 99% interval half-width is about 0.029, so the effective
  pass band is about [0.965, 1.035]. A correct estimator whose outcome regressions are
  misspecified has an IC variance that is asymptotically *conservative* (the plan's own
  argument), so its ratio may sit above 1. Pass probabilities at 1.03 and 1.04 are 0.79 and
  0.46, and at 0.97 it is 0.85. Pilot h1-h2 at 32k read 1.11 to 1.14. The upper failure would
  be routed as "slow calibration" (row 3). The kurtosis estimate from 200 draws (SD about 0.35)
  is also uninformative: at k=1 the pass probability at 1.03 drops to 0.65.
  - Fix: in the design test, report pass probability over a ratio grid. Split row 3 into
    lower-band and upper-band failures. Declare the guide's red-cell readings: finite-sample
    red, conservative reading, defect suspect (guide/studies.md "Red cells"; an interval wholly
    below 1 is a defect suspect by rule).
  - Changes the declaration.
- **S2. The routing's thresholds are applied by eye.** `gates()` reports W rates but encodes no
  decision, and the routing rows are not computed (guide "Design rules": gates are read by
  code). Emit `routing` in gates.json. Changes the declaration.
- **S3. No correctly specified arm.** guide/studies.md "Nuisances in estimator studies" says the
  correctly specified arm gates. Here every arm misspecifies the iterated outcome regressions,
  and with continuous W and Y history no main-terms logistic model can specify them correctly.
  Declare the exemption and name the dense control (B2) as the cell that isolates the
  estimator. No cell gates or labels a learner (pass). Declaration text only.
- **S4. The plan's sparsity text uses the wrong effective counts.** The weight-Kish of 430 is
  not the Kish the warning reads (257 for never, 156 for always at 32k; 15 and 18 at 2k). The
  "max cumulative weight 2,512 / 5,297" figures are sample maxima: my 2M draw gives 264 /
  1,044. Text only.
- **S5. A refusal crashes the run.** The library refuses an unsupported regimen with
  `LongitudinalError` (`sequential.py:3592`), which is not a `DataError` (`exceptions.py:156`
  against `exceptions.py:165`). The driver catches only `DataError` (`a1_driver.py:60`), so such
  a refusal crashes the pool rather than being counted. This is negligible on `_law5` at the
  declared rungs (P(no never-followers in a training fold) ≈ e^-37), but it is real for the
  dense law if `never` were kept: it raises immediately (seen in the probe). Catch
  `CleverlyError`. Changes the driver.
- **S6. W's "most fits" and "under half" leave the 0.5 boundary undefined and use the wrong
  statistic.** Subsumed by B1: use unflagged-fit coverage and declare the minimum count of
  unflagged fits. This answers (c). The G1/W split is not a sound basis for a finding as
  declared. Rebuilt on flags and unflagged coverage at each rung, it is.

## Nits

- N1. `LogisticRegression()` defaults to L2 with C=1. "Fitted by maximum likelihood" (plan line
  52) is only asymptotically true. Say so, or pass `penalty=None`. Doing the latter changes the
  driver.
- N2. The exact quadrature truth (`truth_exact.py`) could replace the 4M-draw Monte Carlo. Not
  needed: the two agree within 1e-4.
- N3. SDR and LTMLE are numerically near-identical on this law (32k sd(psi) agrees to 3 digits),
  so the six G2 cells are about three. The design test's p^6 bound remains conservative.
- N4. G1 is all but certain given the pilot (2k coverage 0.815; power 0.9992 even at a true
  0.92). That is fine for a 3,000-draw confirmation, but plan line 123's "detects 0.90" is the
  less informative number.

## Checklist

1. Law: pass. The truths were recomputed independently; positivity and cells are adequate.
   Wrong effective-count text: S4.
2. Controls: fail (B3, vacuous).
3. Ladder: pass. 2k is the alarm by design and fits without refusal.
4. Pass probability: computed above. Fair only at ratio 1: S1.
5. Something to measure: W is vacuous as built (B1). G2 does not discriminate (B2).
6. Comparator: pass. LTMLE runs on the same draws with the same learners and defaults.
7. Declaration: routing is declared but incomplete (B2, S1, S2).
8. Nuisances: no learner gated (pass). The correctly specified arm is missing: S3.
