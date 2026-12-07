# X151 S1 design review (cluster mass concentration), pre-run

Reviewed: plans `rows/X151/studies/S1-cluster-mass/` at 6b2a458 (design.md, s1.py, analyze.py, _law.py) against
cleverly-tmle 7fec4e78. Probes and scripts: `/tmp/claude-0/x151-s1-review/` (p1-p3.py, truth.py, calc.py, m1.py, folds.py).

## Verdict: run after fixes

The gates (G0, G1) are sound and will answer the confirmation question: G1 fires with probability ~1 on
`iid_giant0.9` and `iid_giant0.7`, and a false confirmation is impossible in practice. One finding is a blocker
for the *mechanism* reading M1 only: on the cross-fitted giant cells the declared prediction is wrong for the
library's actual curve (cluster-respecting folds give the giant cluster's rows nuisances trained on 180 rows), so
M1 will read "prediction outside interval" for a reason that is not the mechanism, and the run does not record
what is needed to tell. The fix is a few extra per-replicate fields and a re-pointed M1; no gate changes.

## Gated cells

| cell | gate | pass / fire probability (computed) | control power (pass prob. when estimator fine) | smallest cell size |
| --- | --- | --- | --- | --- |
| iid_single | G0 control | passes unless true coverage < ~0.91: P(fail) 1.3e-8 at 0.95, 2.6e-5 at 0.94, 3.6e-3 at 0.93, 7.5e-2 at 0.92; SE-ratio leg fails only if true ratio < ~0.87 | >= 0.996 at plausible coverage 0.93-0.95 (probe 20/20 cov 0.95, ratio 0.99; X150 smoke 0.930 at n=1,200) | R=1,000, n=2,000, fold training 1,800 |
| iid_equal201 | G0 control | as above (probe: cov 0.95, ratio 0.95) | >= 0.996 | R=1,000, clusters of 9-10, fold training >= 1,790 |
| re_equal100 | G0 control | as above; CR1 at J=100 equal sizes is near unbiased (probe: cov 0.90 at R=20, noisy) | >= 0.99 if true coverage >= 0.93 | R=1,000, 100 clusters of 20, fold training 1,800 |
| iid_giant0.9 | G1 | fires with prob ~1: simulated coverage 0.575 (homoscedastic IC), 0.51 with the cf IC heteroscedasticity seen in probes; probe R=20: 0.50, all `supported` | n/a (matched: iid_equal201, iid_giant0.9_insample) | R=1,000; giant fold trains on 180 rows (9% of n) |
| iid_giant0.7 | G1 | fires with prob ~1: simulated coverage 0.80; P(CP upper < 0.90 at true 0.80) = 1 | n/a | R=1,000; giant fold trains on 540 rows |
| iid_fewlarge | G1 | will not fire: predicted ratio 0.913, coverage ~0.926 | n/a | R=1,000; fold training >= 1,332 |
| re_fewlarge | G1 | unlikely to fire (no closed form; 4 clusters of 15% carry b) | n/a | as above |
| re_giant0.5 | G1 | P(fire) ~0.1-0.3: ratio ~0.82 (iid part 0.866, giant b adds SD 0.5*0.015 that CR1 cannot see), coverage ~0.88-0.89 | n/a | R=1,000; giant fold trains on 900 rows |

G1 false-confirm: a cell at true coverage 0.95 reads CP upper < 0.90 with P = 7e-21; at the alarm line 0.90 itself,
P = 0.0045 per cell (~2% over five cells). G1 needs p-hat <= 0.874 at R=1,000; G0 needs p-hat >= 0.908.

## Checks

1. **Law.** Truths recomputed independently by Gauss-Hermite quadrature (Q depends on w0, w1, w3 only; 60^3 nodes,
   40 nodes in b): iid 0.144614 vs driver 0.144627; re 0.132565 vs driver 0.132600. Differences 1e-5 and 4e-5,
   below 0.2% of the estimator SD (~0.023). The `re` target is right: b is independent of (W, A) and of the fixed
   sizes, so E[Y | A, W] is the b-marginal curve, and the library's row-weighted ATE (cluster.py:690-693
   "row-weighted mean") is E_W E_b[expit(l1+b) - expit(l0+b)], which is what `truth("re")` computes. Positivity:
   the clip binds on ~0.35% of rows (linear predictor SD 0.84). SD over b of the cluster ATE is 0.015, which sizes
   the re cells' unestimable giant component.
2. **Controls.** iid_single, iid_equal201, re_equal100 fail only if the clustered or unclustered IC variance is
   wrong at well-spread mass (or the law/learners are broken); they pass with >= 0.99 at any plausible coverage.
   equal201 matches giant0.9's J but not its fold structure; the fold-matched comparator is
   iid_giant0.9_insample (reported). Together they separate mass from J and from folds. No missing control blocks
   the gate: the gate's ability to fire is shown by giant0.9 itself (predicted ~0.5).
3. **Sizes / folds.** Default is 10 cluster-respecting folds (`random_partition`, crossfit.py:1260ff). Measured over 20
   seeds: giant0.9 puts 1,819 rows in one fold, whose nuisances are trained on 180 rows; giant0.7: 1,459 rows trained
   on 540; giant0.5: 1,099 on 900. This changes the IC (probe R=20: IC SD 1.20 on giant rows vs 1.02 elsewhere in
   cf; 0.99 vs 0.97 in sample) and may bias psi (cf bias -0.0058 = -0.24 SD at R=20, not significant). It does not
   threaten G1 (a `supported` interval that under-covers is the defect either way, and in sample coverage is as bad:
   probe 0.40 at R=20, smoke 0.555), but it breaks M1 (finding B1).
4. **Pass probability.** Table above. design.md:81-86 numbers: "coverage about 0.61" assumes a fixed SE; with the
   chi-square(1) giant-sum term it is 0.575, and 0.51 under the cf heteroscedasticity. "G0 false-fail below 1e-6"
   holds only at true coverage 0.95 (S2).
5. **Something to measure / mechanism.** The derivation holds for the library's estimator: the stacked IC has mean
   ~1e-16 (probe), `influence_variance` is J*var(sums, ddof=1)/n^2 (cluster.py:162-166), so the giant's sum is minus
   the rest and E[V_hat]/V = (1-H)J/(J-1) under a homoscedastic curve (simulation reproduces 0.437, 0.714, 0.867,
   0.954, 0.996). It does not hold for the cross-fitted giant cells: with giant-row IC variance r*sigma^2 the ratio
   is sqrt(J/(J-1) * [N_g r (1-s)^2 + (n-N_g)(1 + s^2)] / [N_g r + n - N_g]) in general; simulated directly it is 0.372 at r = 1.44, s = 0.9, against the declared 0.437, and the R = 20 probe measured 0.38.
   No check is vacuous: G1 cells can fail (iid_fewlarge, re cells are expected not to fire), G0 can fail.
6. **Declaration vs analyze.py.** Gates match exactly: G0 cells, 0.93 on CP upper and on bootstrap upper, errors == 0
   (analyze.py:310-311); G1 cells, supported share >= 0.95 and CP upper < 0.90 (313-314); CP is the two-sided 99%
   interval (278-281), bootstrap 0.005/0.995 of 2,000 resamples. Differences: M1 excludes the insample cells
   (analyze.py:317) where design.md:77 says "each iid_giant cell" (ambiguous); errors in G1 cells are dropped silently
   from coverage and label share (N3).
7. **Nuisances.** Correctly specified arm gates: outcome logit is linear in [A, W] plus A*w3, inside the pairwise
   interaction model; propensity is logistic up to a rarely binding clip. Under `re` the outcome model is
   misspecified for the b-marginal curve but the propensity is correct (design.md:43-44 says so). No learner is
   gated; labels are read, not set. Note `LogisticRegression` default L2 (C=1) shrinks the 180-row giant-fold fits.

## Findings

**B1 (blocker for M1; gates unaffected; fix changes the declaration of M1 and the driver's output fields).**
The M1 prediction sqrt((1-H)J/(J-1)) assumes a homoscedastic centred curve. In the cross-fitted giant cells the
giant's rows get nuisances trained on 180 (s=0.9) or 540 (s=0.7) rows, their IC variance rises (probe 1.20^2 vs
1.02^2), and the expected ratio falls to ~0.37 at s=0.9. At R=1,000 the 99% SE-ratio interval is about
(0.35, 0.40) (m1.py), excluding 0.437: M1 will read "mechanism not confirmed" when the mechanism is exactly the
declared one. The driver saves no IC summaries, so the misreading could only be diagnosed by rerunning.
Smallest fix: in s1.py record per replicate the giant cluster's sum S_g, sum over other clusters of S_j^2, and the
IC variance on giant and non-giant rows (cheap; the IC is `e.influence_curve`); in analyze.py compute the prediction
from those (E[V_hat] from the recorded pieces vs SD(psi)^2), and read the homoscedastic formula on
`iid_giant0.9_insample` (add it to M1). Declare that M1 is read on the insample cell and on the recorded-piece
prediction for cf cells.

**S1 (should-fix; changes declaration text).** guide/studies.md "Coverage readings" asks for >= 3,000 disjoint draws
before narrating an under-coverage reading; G1 narrates from R=1,000. Declare the waiver with its reason: the gate
uses the exact 99% CP upper bound below 0.90, whose chance reading at true 0.95 is 7e-21 and at 0.90 is 0.0045, and
the cells expected to fire sit at 0.51-0.80. Alternatively pool the giant ladder for the narration.

**S2 (should-fix; changes declaration text).** design.md:84-86: G0 false-fail "below 1e-6" assumes true control
coverage 0.95. Cross-fitted logistic TMLE at n=2,000 may sit at 0.93-0.94 (smoke 0.930 at n=1,200): per-control
false-fail 2.6e-5 at 0.94, 3.6e-3 at 0.93, 7.5e-2 at 0.92; family up to ~1% at 0.93. State the range; no threshold
change needed.

**S3 (should-fix for the fix's needs; adds reported fields/cells, no gate change).** The study does not yet answer
what the fix needs. (a) Under iid the loss depends on 1-H, not on J_eff=1/H: giant0.3 has J_eff 11 but coverage
~0.93, so the iid ladder already shows a J_eff >= 40 floor would over-refuse declared-iid clusters; but floors exist
for real dependence, and the re arm has only fewlarge (J_eff 10.9) and giant0.5 (J_eff 4). Add `re_giant0.3`
(J_eff 11) and one re design at J_eff ~ 25-40 (e.g. 2 clusters of 15% plus 98 sharing 70%), so a J_eff rule can be
compared with a Carter-Schnepel-Steigerwald G* rule where they disagree. (b) Record, from the same replicates, a
leverage-adjusted (CR2-type, S_j^2 / (1 - N_j/n)) SE: under iid and a homoscedastic curve it is unbiased at every share
(E[S_g^2]/(1-s) = N_g sigma^2), and under re it is not, which is the discriminating fact for "correct the
variance" vs "refuse by effective count". Costs nothing extra if B1's fields are saved.

**N1 (nit; declaration text).** design.md:81-82 "coverage about 0.61": 0.575 with SE variability (homoscedastic),
~0.51 in the cf cell. Does not move the gate.

**N2 (nit; changes seed rule).** cf and insample cells of the same design use different data streams (crc32 of the
cell name). Seeding by (law, design) would pair iid_giant0.9 with iid_giant0.9_insample (and fewlarge pairs), making
the fold-confound contrast paired.

**N3 (nit; analyze.py only).** G1 cells drop errored replicates silently (analyze.py:294-297); print errors per cell
in the gate line and declare that a G1 cell with more than a few errors is diagnosed before reading. Probe: 0 errors
in 120 fits.

**N4 (nit; declaration text).** "Otherwise ... closes as a false alarm" (design.md:75-76) would also clear a cell that
under-covers badly while labelled `supported` in, say, 93% of replicates. Probe labels were deterministic (20/20
`supported` cf, 20/20 `experimental` in sample), so the risk is small; a third reading "under-covers, label mixed:
diagnose" closes it.

Timing check: one fit takes 0.1-0.3 s (probe), 13,000 fits ~15 minutes on 4 cores as declared.
