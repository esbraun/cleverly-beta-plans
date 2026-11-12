# Fix-5 plan review (rev 1)

**Verdict: replan.** The exact-law numbers, the code citations and the probes reproduce. The
choice of the tail-size rule over a correction does not hold, though. It rests on a diagnosis that
the committed draws contradict: a Wald interval with a non-random SE of the right size covers 0.946
to 0.957 at n = 4,000 to 5,000. So the whole shortfall comes from how much the plug-in SE varies
from sample to sample, and from its coupling with the error. A lower-dispersion variance estimator
is exactly the correction the fix tier prefers, and the plan rejected it without a probe, on an
argument that does not apply to it.

Counts: 1 blocker, 4 major, 5 minor, 0 nit.

Reviewer: Opus, 2026-11-12. Code at cleverly-tmle `1136744`. Scratch scripts cited below are in
`rows/Fix-5/review-probes/`
(`kq.py`: independent law-B quadrature; `oracle_sd.py`: fixed-SD coverage). Every command ran
from `/home/user/cleverly-tmle` with `.venv/bin/python`.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| law B `p4`: `ate` SD 1.6949, skew 8.68, kappa 3,260.86, `n_kappa` 52,158; `ey` SD 1.7708, skew 7.41, kappa 2,764.97, `n_kappa` 44,224 (2.2) | **verified independently.** My own quadrature, with its own law primitives and not the probe's or the module's helpers, gives `ate sd 1.6948666663 skew 8.6756 kappa 3260.8592 n_kappa 52158` and `ey sd 1.7707718835 skew 7.4147 kappa 2764.9682 n_kappa 44224`, mass 1.0, identical at dose orders 30 and 40 (`kq.py 30`, `kq.py 40 20`). The contrast −0.111486321123518 equals `B.contrast('p4')` = −0.111486321123517 |
| `BOUNDS["p4"]` 1.6238 is a loose 200k-draw pin (2.2) | verified (`mtp_boundaries_common.py:836-842` against 1.69487) |
| committed SE and RMS ratios with 99% intervals, coverage, quartiles, corr(error, SE) (2.1) | reproduced for every row in the plan's table (`probes/varratio.py`, `probes/committed.py` logic) |
| Jensen gap: SE ratio / RMS ratio 0.962 to 0.966 against 1 − CV²/2 (2.1) | verified (for example 0.9310 / 0.9649 = 0.965) |
| "Every RMS-ratio interval contains 1" (2.1) | **true only for the rows in the table.** Two committed `p4` truth rows the table leaves out exclude 1 (finding 2) |
| Edgeworth: 0.029, 0.033, 0.062 at n = 5,000; −0.008 for law B; about 0.003 at `2 n_kappa` (2.5) | verified: `edgeworth_loss` gives 0.0294, 0.0333, 0.0624; law B −0.0083 at n = 4,000; 0.0034, 0.0030, 0.0026 at `2 n_kappa` |
| probe 1 interval coverages and widths (2.6) | reproduced exactly (`probes/analyze.py probes/primary.parquet`); BCa width 1.044 to 1.048 |
| probe 2: full-refit BCa covers 31 of 81 Wald misses and misses 1 of 30 covered draws (`ey`: 23 of 63, 1 of 30) (2.6) | counts verified from `fullrefit.parquet`. The projection to 0.927 is model-based. Extrapolating directly (919 × 29/30 + 31) gives about 0.919, no better than Wald. The rejection holds more firmly |
| probe 3, probe 4 | not rerun (probe 4 is 480 SDR fits, over the 5-minute limit). Probe 4's learner is `RichPseudo`, not the default (finding 5) |
| law P kappa from one 10⁶-row fit: chunk range 833 to 3,342, two SDR seeds 1,733 and 3,682 (2.3) | verified from `k_sdr_11.log`. This noise is why 4.1's declared 10⁸-draw computation is needed |
| remainder 0 under the exact ratio; linear-remainder verdict "not exposed" (3) | agreed. No regression is fitted on an estimated index. `classifier_ratio` guards the odds only at 1 − 1e-12 (`src/cleverly/learners/density_ratio.py:48`), so `OracleRatio` ratios up to about 1,800 at law-B node 2 are not truncated |
| `C_KAPPA` 0.25, `WALD_REGIME_FACTOR` 2, `WALD_GATED_STEP` 400, `n_kappa` formula (0) | verified at `discrete_law_longitudinal_horizon.py:55-57`, `long_horizon_design.py:63-68`, `longitudinal_sdr_properties.py:222-225`, `long_horizon_sampling_sd.py:403-412` |
| `sparse.py` threshold, formula and advice texts (0, 2.4) | verified (`sparse.py:1-41, 72, 219-246, 365-391`) |
| density route at about 104k needs 4,471 bins, which is infeasible (4.3) | verified: ceil(320 · (104,400/2,000)^(2/3)) = 4,471 |
| truth twins need "about 923" of 1,000 covered (6.3) | **925** (the least k whose 99% Clopper-Pearson lower bound is ≥ 0.90). Pass probability 0.9967 at 0.945, 0.909 at 0.935 |
| Wald control passes unless 931 or more cover; probability about 0.89 at 0.92 (6.2) | verified: max 930; 0.891 at 0.920, but 0.812 at 0.923 (finding 8) |
| calibration twins: CV of SE about 0.09 at `2 n_kappa`; band not moved | verified: 0.177/2 = 0.088; Jensen gap 0.996. Normal-approximation pass probability is 0.987 at R = 2,800 with true ratio 0.996 |
| memory below 1 GB per worker at 118k (6.5) | plausible (15 GB for four 10⁶-row fits) |
| file:line citations (0, 4) | all opened. Two are off (finding 7); the rest say what the plan says |

## Findings

### 1. BLOCKER: a low-dispersion variance correction is rejected on a diagnosis that does not apply to it, and the shipped refusal text is false

**Evidence.** The plan's own reading is that the plug-in variance is right on average, and that the
interval misses in draws whose SE is small because they hold no large-ratio row (corr(error, SE)
−0.75; the lowest SE quartile covers 0.70). That locates the defect in how much the SE estimator
varies from sample to sample, not in the Wald construction. A Wald interval with a fixed SE of the
right size covers nominally on the committed draws (`oracle_sd.py`):

```text
pricing_ltmle_tau5 ey[price_down]:  wald 0.917  fixed-SD 0.957  fixed-RMS-SE 0.952
pricing_ltmle_tau5 ate[price_down]: wald 0.916  fixed-SD 0.956  fixed-RMS-SE 0.952
pricing_sdr_tau5   ey[price_down]:  wald 0.923  fixed-SD 0.952  fixed-RMS-SE 0.946
pricing_sdr_tau5   ate[price_down]: wald 0.919  fixed-SD 0.953  fixed-RMS-SE 0.947
p4_sdr (n = 4,000):                 wald 0.936  fixed-SD 0.948  fixed-RMS-SE 0.943
p4 LTMLE (n = 4,000, R = 26,400):   wald 0.939  fixed-SD 0.949  fixed-RMS-SE 0.947
```

So the estimator's skew is not what costs coverage at n = 5,000. The cost is the SE's own noise and
its coupling with the error. An SE that reads the tail from the ratio rather than from the rows
removes most of both. Two such estimators are built from standard steps:

- the targeted (substitution) variance estimator of Tran, Petersen, Schwab and van der Laan (2023),
  a TMLE of σ² = Var D. That is TMLE-first, and it needs only consistency of σ̂ (Slutsky), so no
  new limit theorem;
- a change-of-measure plug-in of E[D²]. Use E_g[r_t² X | H_t] = E_{g^d}[r_t X | H_t], evaluated at
  each row's policy dose d(A_t), which the classifier route already stacks, and run the same
  sequential regression backwards over the nodes, as ICE does. Under `price_down` every row
  contributes its shifted dose, which lands where the ratio is large, so the tail is sampled at the
  rate of g^d rather than g.

The plan rejects (b1) for three reasons. "Targets a bias ... 2.1 finds absent" misreads what
(b1) fixes, which is dispersion and coupling, not bias. "Needs the conditional laws of every
L_t" is not true of the sequential form. "With exact ratios the ratio contributes no
estimation variance" is irrelevant to the SE's sampling noise. The source the plan leans on says
the same thing. Hall (1988, *Ann. Statist.* 16) as read in `band-finite-sample-sources.md` §3
writes that percentile-t intervals "fluctuate erratically ... unless the variance estimate σ̂² is
chosen carefully". The refusal text in section 1 ("a variance estimated from such a sample cannot
contain their contribution") would ship a false general claim.

Other candidates I checked, which do not change the verdict:

- A t reference with Kish degrees of freedom n/κ̂ − 1 (median df about 10) covers 0.933 to 0.939
  at 1.41 times the Wald width, so it is worse than the bootstrap-t. Command:
  `python -c` over `probes/primary.parquet` with `t.ppf(0.975, 5000/kappa - 1)`.
- An Edgeworth or moment-corrected interval with sample moments behaves like the equal-tailed
  bootstrap-t already probed (Hall 1986 §3.3 uses the same μ̂₃ and μ̂₄, and these run 3 to 8 times
  below the law's). The probes cover it adequately.

The tail-size rule is the project's rule, and its twins cost about 84 CPU-hours, so it is not
the cheap choice. But it improves no interval a user gets at n = 4,000 to 5,000, and the
correction that could do so was never measured.

**Remediation.**

1. Before choosing a route, ask the local research thread for a first-hand reading of Tran et al.
   (2023), *J. Causal Inference* 11: the estimator definition, its consistency theorem, and the
   near-positivity simulation.
2. Probe a feasible low-dispersion SE on the committed draws. The pricing `tau5` primaries are
   1,000 refits, about 0.3 CPU-hours per probe 1. Probe first with the exact ratio and the
   change-of-measure sequential plug-in, then with a learned classifier. Report coverage, the
   lowest-SE-quartile coverage and corr(error, SE).
3. If it moves coverage materially toward 0.95, replan Fix-5 as that correction with its own
   registered study (twins become its large-n checks). If it does not, record the measured number
   in the refusal text instead of the general claim.

### 2. MAJOR: "the influence-curve variance is unbiased on average" is overstated; the diagnosis table omits rows that contradict it

**Evidence.** `probes/varratio.py` output, rows the plan's table leaves out:

```text
boundaries_ltmle ey_regimen[p4]: SEratio 0.9111 [0.8602,0.9680]  RMS-SE ratio 0.9322 [0.8803,0.9922]
boundaries_sdr   ey_regimen[p4]: SEratio 0.9105 [0.8584,0.9699]  RMS-SE ratio 0.9343 [0.8813,0.9964]
boundaries_ltmle ate[p4]:        RMS-SE ratio 0.9415 [0.8901,1.0014]
```

On the n = 5,000 primary-learner `p4` rows, empirical SD·√n is 1.73 to 1.85 and RMS SE·√n is 1.63
to 1.73. The point estimates of every RMS ratio in the plan's table also sit at 0.965 to 0.990,
all below 1. The data fit a small downward bias as well as none. A plausible mechanism is
in-sample nuisance variability, (P_n − P_0)(D(Q_n*) − D(Q_∞)), weighted by heavy ratios, which the
plug-in omits. The plan does not examine it.

**Remediation.** Add the omitted rows to 2.1. Restate the reading as "no bias detected on the
pricing and calibration cells; the primary-learner `p4` rows read RMS 0.93 to 0.94". Check
whether a cross-fitted or jackknife variance moves those rows. Drop "unbiased on average" from
the refusal text, or replace it with the measured range.

### 3. MAJOR: relabelling `G39.ltmle.tau5` and `G39.sdr.tau5` to supported gives users at n = 5,000 a dishonest label; this is new relative to the accepted X4 precedent

**Evidence.** Under `MEASURED_LIMITS` (`_support_rows.py:2426`, `_with_shortfalls` at
`:2618-2630`) a fit reads `supported` with a note. Under `SHORTFALLS` (`:2386`, `:2408-2419`) it
reads experimental. The accepted precedent `G23.in_sample` (`:2510-2516`) applied the limit where
the committed n was 0.43 of `2 n_kappa` (2,000 against 4,652). Here n/(2 n_kappa) is 0.04 to 0.11,
and the plan proposes no change to the interval users get, so a 5-node fit at the sizes users run
moves from experimental to supported while its measured coverage is 0.916 to 0.923. Three facts
make it worse, and none applied to the X4 case:

- The fit cannot check the limit. The in-sample kurtosis has a median of 451 to 479 against a law
  value of 1,362 to 3,682 (2.4), so a user's own estimate of `n_kappa` is 3 to 8 times too small.
- `SparseInfluenceWarning` fires on 99.4 to 100% of these fits and advises BCa (`sparse.py:367-371`),
  which probes 1 and 2 measure at no better than Wald.
- The roadmap's closure text for `mtp-pricing-calibration` (`roadmap.md:533`) and the owner's
  2026-10-16 choice (`support_dispositions.py:1340-1345`) tie the experimental label to these
  fits until a re-declared cell passes. A twin at 24 times the size is not the fit users run.

**Remediation.** Keep `G39.*.tau5` Wald experimental unless finding 1 yields a correction that
passes at the user n. If the owner still prefers a stated limit, put open question 5 to Eric with
these three facts, the ratio 0.04 to 0.11 and the in-sample kurtosis gap stated plainly. Do not
present it as following automatically from the X4 precedent.

### 4. MAJOR: the classifier-route `p4_sdr` twin cannot validate `G24.mtp.in_sample`

**Evidence.**

- `G24.mtp.in_sample` (`_support_rows.py:3783-3790`) is the two-node SDR key on the density
  route, and its docstring says the density rows of `mtp-boundaries` stand on it
  (`:4163-4165`). The twin runs `ratio="classifier"` (plan 4.3), which is the key of
  `G39.sdr.tau2`, not `G24`.
- The row declares no learners, so `SupportRow.matches` (`_support.py:1108-1125`) covers any pseudo
  learner, including the default unclipped `SuperLearner` (`longitudinal/estimator.py:7378-7392`).
- The twin reads `UnitRangePseudo`.

The plan's 7.3 row for `G24.mtp.in_sample` ("supported with a stated limit naming ... the SDR
twin") would cite evidence from another route and another learner. This is a quality-for-time
trade on this one label, because the density alternative was dropped at 130 CPU-hours.

**Remediation.** Give `G24.mtp.in_sample` only a measured note naming the below-rule `p4_sdr`
reading and stating that its in-regime twin ran on the classifier route with a projected
learner. Do not cite the twin as validating the density key. Alternatively, run the
fixed-bin density twin of open question 4 if the row is to claim it.

### 5. MAJOR: retiring `X40-sdr-heavy-ratios` and calling the shortfall "not SDR-specific" conflicts with probe 4 on the default route (open question 1)

**Evidence.**

- Probe 4 reads an SDR-specific shortfall with an unprojected rich pseudo learner (SE ratio 0.80,
  coverage 0.904, R = 240), and `UnitRangePseudo`'s docstring records the same miss from X40
  (`mtp_boundaries_common.py:820-831`).
- The default `pseudo_learner` is unclipped (`estimator.py:7378-7392`; `longitudinal-tmle.md:2226`).
- Default fits match `G24.mtp.in_sample`, which reads supported with no shortfall
  (`support_dispositions.py:1656-1660` puts the `mtp-boundaries` property cells in `NO_SHORTFALL`).
  So the route is reachable by default and carries no label.

But probe 4 measured `RichPseudo`, not the default Super Learner. The primary `boundaries_sdr` rows
fit an unprojected `LinearRegression` and pass (`canonical_mtp_boundaries.py:258, 284-325`), as do the
pricing SDR rows (`canonical_mtp_pricing.py:287`). So "real hazard on a default path" is not yet
established. The plan's 7.2 rewrite ("not SDR-specific") and the owner retirement would publish a
claim its own probe contradicts for one learner class.

**Remediation (which rule applies).** The default route lies outside the owner's cells, so the
TRACKER rule ("a defect that a fix thread finds outside its own cells joins the fix table at the
rank its harm sets", Eric 2026-11-11) applies. The README ranks Eric's words above
`guide/science.md`. Inside Fix-5, three steps are needed:

1. Add a reporting cell that measures the default `SuperLearner` pseudo learner on law B `p4` at
   n = 4,000, with its R computed. This is what decides whether the hazard is real.
2. Keep the heavy-ratio caveat in `longitudinal-tmle.md` for unprojected pseudo learners. Do not
   write "not SDR-specific" without that qualifier.
3. If the default cell confirms the shortfall, file it at the rank "interval below level on an
   output labelled supported", above Fix-5's own tier. Do not retire `X40-sdr-heavy-ratios` with
   text implying SDR is clear until that item closes.

### 6. MINOR: the page and test list is incomplete

**Evidence.** From `grep -rn "X40-sdr-heavy-ratios\|mtp-pricing-calibration\|G39\.ltmle\.tau5\|G39\.sdr\.tau5\|G24\.mtp\.in_sample" docs tests`:

- `tests/unit/test_longitudinal_repeats.py:831-838`. Its premise is that `G39.ltmle.tau5` has a
  Wald shortfall, which breaks if the shortfall moves.
- `tests/unit/test_long_horizon_design.py:690-708` iterates every truth row of `REPORTING_ROWS`,
  and `tags[key.slug]` raises `KeyError` for `mtp-pricing`.
- `docs/technical-reference/method-evidence/mtp-pricing.md:301`, the Limits row "the four tau = 5
  price_down primary rows are experimental". The plan cites only `:63-67`.
- `tests/studies/canonical_mtp_pricing.py:61` (docstring names the owner).
- `tests/studies/support_cases.py:2726-2747`, if the G39 rows gain cells.
- `red-cells.md:232-240`, which regenerates.

**Remediation.** Add these to sections 4 and 7.

### 7. MINOR: two citations are off

**Evidence.** `TRUTHS` is at `mtp_pricing_common.py:340-363`, not `:141-163` (that range holds the
plan maps). The two `p4` branches are at `mtp_boundaries_common.py:592-594`, not `:588-591`.

**Remediation.** Correct them in 5.2 and 6.1.

### 8. MINOR: the Wald control's power and the BCa budget

**Evidence.** At R = 1,000 the control shows the shortfall with probability 0.891 at a true
coverage of 0.920 and 0.812 at 0.923 (SDR `ey`). R = 1,800 gives 0.9945 and 0.9815
(`binom.cdf(kmax, R, p)` with the Clopper-Pearson rule). The BCa cells share those fits, so their
cost scales by 1.8. The plan's 48 CPU-hours at R = 1,000 is itself high: 0.45 s (`LTMLE`, two plans)
and 0.13 s (`SDR`) times 200 fits times 1,000 gives about 32 hours. No law-B per-fit time at about
10⁵ rows is measured, although 9 of the 84 CPU-hours rest on it.

**Remediation.** Have the design test size the control at both rates. Recompute the budget from
measured per-fit times for law P at R = 1,800 and for law B at n = 104,400.

### 9. MINOR: the `SparseInfluenceWarning` edit is deferred to a follow-up (open question 3)

**Evidence.** Probes 1 and 2 already read BCa at no better than Wald on these fits, and the row
measures BCa in its own study. Deferring the conditional edit of `_IN_SAMPLE_ADVICE` to a follow-up
contradicts "fixed in this row".

**Remediation.** Declare the edit in Fix-5, conditional on the BCa reporting reading (for
example, below 0.94), with the measured number in the text.

### 10. MINOR: the `tau3` border case reaches a data-scientist page

**Evidence.** The plan puts `price_down` at three nodes at a `2 n_kappa` of about 5,030 against
n = 5,000 (2.3). The sequential-pricing tutorial fits `price_down` at three nodes
(`docs/examples/sequential-pricing.ipynb`). Section 7.4 says no data-scientist page changes, but
that holds only if 4.1 classifies the `tau3` rows as gated.

**Remediation.** State the branch: if `tau3 price_down` classifies below the rule, name the label
and text change for `G39.ltmle.tau3` and for the tutorial, and run the reader review.

## Checks with no finding

- Theory (estimand, EIF, exact-ratio remainder, linear-remainder verdict): no finding.
- Witnesses 1 to 7 cover the vanishing components (second branch, cumulative product, `OracleRatio`
  ratio and mutation, guard mutation). Witness 6's estimate comparison against the density route
  would catch a stacked-column-order error. No finding.
- Twin sizes at the least multiple of 400 at or above `2 n_kappa`, the declared red-cell reading
  (6.4), and the coverage-floor and SE-shrink controls (SE × 0.70 gives coverage about 0.83, whose
  upper bound is below 0.90 at R = 1,000): no finding.
- Open question 2 (twins for passing below-rule cells, none for `up_learned_density_tau5`): agree.
- Open question 4: agree for the `G39.*.tau2` twins. For `G24`, see finding 4.
- Open question 6: agree, and also tell the owner that no interval users get changes (finding 3).
