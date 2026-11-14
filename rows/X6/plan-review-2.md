# X6 plan review 2 (rev 2)

Reviewer: adversarial statistical review, 2026-11-13. Plan read: `rows/X6/plan.md` rev 2 and its
"Rev 2 changes" table, `plan-review.md`, `sources.md`, `exploratory/` (`b1_*`, `size_s.*`,
`registered_eff.*`). Code read at cleverly-tmle `d25c4631` (`inference/sparse.py`,
`tests/studies/repeated_sizing.py`, `tests/studies/continuous_survival.py`,
`continuous_survival_law.py`, `tests/studies/evidence/seeds.py`). I re-ran no fits. I did two
sizing computations with the shared `calibration_pass`:
`exploratory/review2/sizing_check.py` and `paired_check.py`, whose output is in `paired_check.out`. The
accepted items in the brief are not re-raised.

## 1. Review 1's findings

| finding | status | note |
| --- | --- | --- |
| B1 (PV below IC at the gated times) | **resolved** | The diagnosis ran on 1,040 + 600 fresh draws, with fitted against true hazards and fitted against true weights. It shows that PV's formula is exact at the truth (within 0.002 at 18 targets) and that its deficit comes from the hazard fit. PV alone is rejected, and the ratios are stated with their direction. The re-decision (S) is sound in principle (2 below). Its predicted readings and its sizing are overstated (N1) |
| M1 (no misspecified gated cell) | **resolved in substance** | Because S ≥ IC on every draw, PV's missing drift term cannot make S narrower than IC. V7 can therefore fail S only by over-width, which the paired rule does read. The cell's declaration needs two fixes (m1) |
| M2 (events floor) | **resolved, but not fully specified** | The three floors are sound measures, but the fallback does not say which interval's rows set them (N3) |
| M3 (paired rule) | **resolved** | Sound. S ≥ IC per draw means S's mean SE and its coverage are at least IC's on the same fits. S can therefore fail a row that IC passes only at the upper edges (SE ratio above 1.07 or coverage above 0.98), which is the right thing for the rule to catch |
| M4 (wrong-hazard control) | **resolved** | Both replacements can fail. Under the treatment-only hazard the plug-in is off by about 2.5 SE per fit at n = 1,000 (`X91-G-design.md` 517: 0.288 against 0.2354 at 4,000), far past the 0.2 SD margin. No finding |
| M5 (bootstrap) | **resolved** | B2 stays experimental and reported only. B1 reads experimental until R3(i) confirms the conditions. Warp speed is a screen only, consistent with R4 (Corollary 2, Assumption 3.9). R comes from the family rule, the budget is restated, and B = 500. One minor item (m6) |
| minors and nits | **resolved** | C1 text, the drop-cross-term prediction, the restricted-horizon support check (a separate check is justified because `()` is not the only measured value), C5 dropped, BCa B, C8 withdrawn (with m2), T-e3 order, prototype weights, both nits |

## 2. S, the switched variance (the row checks)

**Is a data-driven switch sound? Yes, no finding.** IC and PV are each consistent for P₀D*² under
uniformly consistent nuisances (2.1.3). Any measurable selection between two consistent
estimators is therefore consistent. In addition, `variance_rel_sd` is √((κ̂−1)/n), and κ̂ is
bounded for a fixed law and time, so S equals IC with probability tending to one. Selection on
the SE's own dispersion cannot push coverage below IC's: on every draw S ≥ IC, the centre is the
same, and the range-logit interval widens monotonically in the SE. So every downward distortion
the study could miss is bounded by IC's own, and the declared rows measure the upward distortion
(over-width) directly. The switch fires roughly when the effective events fall under about 64
(rel_sd ≈ 1/√events). That is why 93% of draws switch at treated cause 1 with 71 weighted events.
At n = 1,000, S behaves as max(IC, PV) at every first-quartile target. The plan says this (2.1.6),
and it matters for N1.

**Is 0.125 an existing constant with the same meaning? Yes, with two caveats (m7).**
`SPARSE_INFLUENCE_THRESHOLD` (`sparse.py:73`) is the same quantity, the relative SD of the IC
variance estimate. In the library it raises a warning, and here it switches an estimator. Its
docstring calls it "a disclosed post-reading choice" made after the X39 pilots, not a
pre-registered one. "Not tuned on these draws" is true, but the plan should carry both facts.

**Were the predicted SE ratios computed without the evaluation draws? Yes for the ship gate.** The
predictions are the registered IC ratios (registered seeds) times S/IC from seeds
`SeedSequence((20261113, 63, r))`. The new study draws from
`SeedSequence(entropy=record.seed, spawn_key=(scenario, r))` (`seeds.py`), a disjoint stream, so
the paired rule judges S on fresh data. The regeneration (5.2) reuses the registered seeds
(m5).

## 3. New findings

### Majors

#### N1. S's predicted readings and its R = 14,400 sizing are overstated: the pass probability treats predictions as exact, and the coverage quoted for S comes from the more favourable of two runs

1. **Prediction uncertainty is ignored.** `size_s.py` evaluates `calibration_pass` at the six
   predicted ratios as if they were the true values, and assumes that all six cells share the base
   law's ratios. The rows that bind are S's over-width rows where IC is already fine: treated
   cause 1 at 1.031 and control cause 2 at 1.037. There, pass probability falls steeply: at
   R = 14,400 it is 0.99 at 1.040, 0.93 at 1.045, 0.74 at 1.050 and 0.44 at 1.055
   (`sizing_check.py`). The registered IC ratio alone carries a Monte Carlo SD of about 0.008
   (7,586 fits), and S/IC adds 0.004. With SD 0.009 around the predictions, one base-like cell
   passes with probability 0.93, not 0.998. Six cells with independent deviations of that size
   pass with 0.63. With a law-to-law SD of 0.015, which is plausible for V1, V3 and V7, they pass
   with 0.22. So the claim that six cells pass together with probability 0.986 (2.1.4, 5.1) is
   unsupported. The likeliest way for S to fail the paired rule is by chance, on its own over-width
   in cells where the IC needs no help.
2. **"Each cell resized from its own pilot" cannot work as written.** A 500-draw pilot leaves the
   SE ratio's predictive SD at about 0.035, half the band. `guide/studies.md` ("Calibration
   budgets across arms") says the predictive rule cannot size at that SD and prescribes the
   at-target branch, with pilot extension. The new laws (V1, V2, V7) have no registered IC ratio
   to multiply by. The plan also names no cap per cell other than V6's.
3. **S's coverage is quoted from the 600-draw run only.** On the 1,037-draw run (`b1_read.out`,
   `c_max`), which equals S at the first quartile because 100% of those draws switch, S covers
   0.920 at treated cause 2 and 0.925 at RD cause 2. The 600-draw run reads 0.938 and 0.940. That
   run also reads IC at 0.913, while the registered run reads 0.881 and the 1,037 run 0.889, so it
   is the optimistic run. Pooled, S covers about 0.927 and 0.930. At R = 14,400 the calibration
   rule's coverage half then passes treated cause 2 with probability 0.65 on the pooled coverage,
   0.005 on the 1,037-draw coverage and 1.000 on the 600-draw coverage (`paired_check.out`). The
   claim "repairs treated cause 2" (2.1.4) is therefore not supported. The remaining shortfall is
   M1's skewness, with one-sided misses, which no variance estimator removes.
4. **IC's comparison rows move at R = 14,400.** The candidate table gives IC's pass probabilities
   at R = 3,200. At the declared 14,400, IC passes RD cause 1 with probability 0.99 (registered
   ratio 0.976, coverage 0.931), and control cause 1 passes with probability between 0.001 and
   0.999 depending on which run's coverage is used. So the rows that the paired rule's condition
   (1) binds S to, and the rows that can count as a repair, are not the ones the plan names.
5. **The regenerations keep their sizes under S** (5.2, "same sizes"). The functionals study's
   rows sit at R = 3,200. If they take the calibration rule (5.4 does not say, m4), S's predicted
   1.031 at treated cause 2 by the upper quartile passes with probability about 0.67 there.

**Fix.** Compute the pass probability of each cell predictively: integrate over the uncertainty
of the predicted ratio (registered IC ratio, S/IC, and a stated law-to-law term for the held-out
cells). Feed `calibration_pass` the observed coverage pooled over both runs, not the Wald value.
Size each cell by the guide's branch that applies to a 500-draw pilot, with a stated cap. Restate
2.1.4's claims (repairs, 0.986) from the pooled readings. Recompute IC's pass probabilities at the
declared R, and name the rows that condition (1) and condition (2) will in fact read. Check the
regenerated studies' sizes at S's predicted ratios. If the honest family probability stays below
0.95 at a feasible R, say so in 8.1 so that Eric decides with that number. Do not lower the bar.

#### N2. V6's budget and the cloud plan do not hold: a fit at n = 4,000 was measured at about 60 s and 3.2 GB

5.1 estimates 25 s per fit at 4,000 and gives V6 about 100 CPU-h, 25 h on one 4-core runner. That
already breaks the stated limit of under 24 h per runner. `X91-G-design.md` (section 15) measured
about 60 s per fit and 3.2 GB peak memory per fit at n = 4,000, with `--jobs` at most RAM / 3.5 GB.
At 60 s, V6 at R = 14,400 costs about 240 CPU-h, which is about 60 h on 4 cores, and the total is
about 335 CPU-h (about 410 with margin), not 195 / 270. Also, the measured 5.5 s per fit at
n = 1,000 against the registered run's roughly 9 s per fit on average (100 CPU-h for about 39,600
fits, all cells) leaves the margin thin.

**Fix.** Take the per-fit time and memory of each cell from its pilot. Split V6, and any cell over
about 20 h, into seed-range shards with one shard per runner job. Set `--jobs` by memory. Restate
the Summary, 5.1 and 8.1 budgets. The alternative is to declare V6 smaller from its pilot, sized by
the same rule as every other cell. Do not shrink it to fit a runner.

#### N3. The fallback is not fully declared: the floors do not say which interval's rows set them, and they mix two row rules on one rung scale

1. 5.1 reads "a red S row at a rung caps r*", but if S does not ship, the default is IC and the
   floors must label IC. Declare that each floor is computed from the rows of the interval that
   becomes the default, and declare both paths before any run. That covers r*, the share floor and
   `MEASURED_N`.
2. Rule 2 needs "the base at 1,000" to pass at the first quartile. That cell exists only in the
   regeneration (if S ships), at 7,586 replications, where S's predicted rows near 1.037 pass with
   probability about 0.91 each. Under the fallback, the cell is the registered `early-time.csv` (IC,
   which fails). State the cell and its size on each path, or drop the base from rule 2 and rely on
   V3, V6 and the other first-quartile cells.
3. r* places rows read under the calibration rule (first quartile) and under the primary rule
   (median and upper quartile) on one `variance_rel_sd` scale. A calibration-rule red at rung
   about 0.23 (control cause 1 under IC) caps r* below the median rung of treated cause 2 at 1.12
   (0.237, `b1_weights_read.out`). That row is primary, gated and passing today, so more than half
   of its draws would lose `supported`. State whether that is intended. If it is, the docs and the
   fast tier's support tests must expect it. If it is not, declare r* per rule.
4. Say whether V7's rows (a deliberately misspecified law) enter r*.

#### N4. How S composes with PR C's methods is not specified

Rev 2 puts C before A. After A, levels and RDs carry S, but `contrast()` (`smooth_contrast`) and
`ratio()` (`ratio_contrast`) recompute variances from the stored influence curves. So a contrast
would silently report an IC variance beside S-reported inputs, and the switch rule for a contrast
(whose `variance_rel_sd`?) is undefined. 2.1.3 gives PV for any linear functional. A delta-method
contrast needs PV's full target-by-target covariance (the plug-in covariance plus
P_n Σ Ŝ Ŝ_c π̂ ŵ² {Σ_l c_lp c_lq dΛ̂_l − (Σ_l c_lp dΛ̂_l)(Σ_l c_lq dΛ̂_l)}). **Fix:** state in 3.1
that `predictable_variance` returns that matrix, that it is stored on the result, and how
`contrast`, `ratio`, `rmtl` and `rmst` apply S to it, with the switch read on the functional's own
IC. Add a test that `contrast()` of a linear combination equals the S-reported RD under
`"switched"`.

### Minors

- **m1 (V7).** The halving condition ("the IC interval itself uncalibrated, coverage below 0.93")
  must name its targets. At the first quartile IC under-covers on the correct law (0.88), so read
  as written it always fires. Restrict it to the cause-1 targets at the median and upper quartile.
  Add a non-null witness so that V7 is not vacuous at 0.15: the untargeted plug-in's standardized
  bias, or the PV/IC gap against the base law, read on the pilot. State that S can fail V7 only
  upward.
- **m2 ((e), the J-cause coefficient on a grid).** In continuous time, 1{l=j} −
  E[Y | ΔN^{d_l}(t) = 0, F_{t−}] is right. On a grid with large jumps the death martingales at one
  time are correlated (−dΛ_l dΛ_k), and the coefficient that reduces to item 10's c_l conditions on
  no death of any cause at t, which is S(u) and not S(u⁻)(1 − dΛ_l). Write it that way, and require
  T-e1's exact law to have large jumps, so that the wrong conditioning fails.
- **m3 ((c) rev 2 change 3).** An RMTL or RMST at τ is labeled supported for an event share at τ
  anywhere in (0.40, 0.85), but the functionals study measures one τ (2.32, share about 0.75). RMTL
  at a τ near the median weights the sparse early part more heavily. Label `supported` only near
  the measured share, or add a τ at the median.
- **m4 (5.4).** The section 5 preface says "each study below names which rule each row takes".
  5.4 does not, although R = 3,200 is quoted at calibration pass 0.997. Rev 2 adds gated rows to
  that study (pointwise risks and RDs of the restricted-horizon fit), so name the rule and size the
  family by `FAMILY_WISE_PASS`.
- **m5 (5.2).** The regeneration reuses the registered seeds, whose IC ratios entered S's
  predicted ratios, and it would gate t = 0.46 on the draws that motivated the design. The gate is
  5.1, so state that the regenerated early rows describe and do not decide, or gate them only from
  5.1's fresh cells.
- **m6 (5.5).** A 400-replicate bootstrap pilot falls under the same small-pilot branch of the
  sizing rule as N1.2. Name the branch.
- **m7.** State the provenance of 0.125 (post-reading, X39) and that it here selects an estimator.
  Section 6 is stale: it says the docs gain "the PV variance ... and the max rejected" and "C1-C8",
  but rev 2 ships S, rejects PV alone and max everywhere, and has withdrawn C5 and C8. 8.2 says
  1.7% to 3.2%, while 2.1.4 says 1.7% to 4.7%.

### Checks that pass (no finding)

- **The paired rule's logic** (M3 above) and **the shrunk-SE control** (detected with
  probability 1.000).
- **(e) after R1.** The caveats are carried as conditions (a) to (c). The tie rule adopts S3.2's
  forward order (`sources.md` §2(iii)). The Lemma S8 implicit bound on event times is handled by an
  experimental label past the longest measured history. Every citation correction from the
  sources is folded in: Cai and van der Laan *Int J Biostat* 16(2), read as arXiv; vdVW 3.9
  relayed and kept out of the docs until read; Remark 5 refers to the *Biometrics* paper; Lemma S8
  replaces S2.1; R0 cited by arXiv v2 locators only.
- **(d) budget under R4.** The full run is the design, with warp speed a screen only. The arithmetic
  checks (1,559 to 2,728 + 765 CPU-h).
- **Rev 2's changes to (c)**, other than m3 and m4: C1's text, gating the pointwise rows of the
  restricted-horizon fit, the separate support check, C first, and the shared-test edit at
  `test_continuous_survival.py:717`.
- **The B1 diagnosis itself**: fitted against true hazards, true weights, the selection control
  and the PV formula at the truth. The b1 run's SD reading 2.5 to 3 Monte Carlo SEs above the
  registered run at treated cause 2 and RD cause 2 has the same configuration as the registered
  study (checked against `engine()`). The plan's reading of it as chance is defensible, but N1.3
  applies to its coverage.
- **Linear-remainder verdict**: not exposed. S's switch reads the curve's own moments, not a
  regression on an estimated index.
- **7.3 shared-test edits**: each one is needed, and none loosens a gate.

Part (a)'s code (S, `predictable_variance`, the floors, T-a1 to T-a11) may start. The
`continuous-survival-variance` declaration waits for N1 to N4. (b), (d), (e) and (f) proceed as
planned.

Verdict: amend then implement
