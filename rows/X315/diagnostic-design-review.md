Queue as is for this diagnostic, including its disjoint smoke, subject to the separate implementation review and parent launch procedure. Zero blockers, zero should-fixes, zero nits. No declaration change.

| Gate | Planning pass probability | Control power against named mutation | Smallest expected measured cell |
| --- | ---: | ---: | ---: |
| J=1 EY0 D(I) | .968129 | 1, reversed direction on fixed fixture | 403.11 |
| J=1 EY0 D(I)−D(p) | .968129 | 1, population bridge negates narrowing | 403.11 |
| J=1 EY0 Guarded | ≥.999968* | 1, unrelated arm | 403.11 |
| J=1 log RR Guarded | ≥.999968* | 1, natural RR SE | 403.11 |
| J=3 EY0 Guarded | ≥.999968* | 1, unit design weights | 403.11 |
| Augmented declared ATE Guarded | ≥.999968* | 1, wrong measured mask | 151.41 |
| Augmented parametric ATE Guarded | ≥.999968* | 1, moved first pass | 151.41 |
| Augmented booster ATE Guarded | ≥.999968* | 1, moved sampling tilt | 151.41 |
| Medium vs high ATE Guarded | ≥.999968* | 1, wrong arm map | 157.51 |
| Medium vs high log OR Guarded | ≥.999968* | 1, wrong arm map | 157.51 |
| Medium vs high log RR Guarded | ≥.999968* | 1, wrong ratio scale | 157.51 |
| Low vs high log RR Guarded | ≥.999968* | 1, wrong arm map | 157.51 |
| ATC lower Guarded | ≥.999968* | 1, wrong carrying arm or signed SE | 188.87 |
| ATC upper Guarded | ≥.999968* | 1, wrong carrying arm or signed SE | 188.87 |

**Joint planning lower estimate .9358771** for the two tests and all 12 screens. *The sign tail is a normal approximation. The control column refers to deterministic fixtures or direct checks under the specified mutation, never to detection of an arbitrary stochastic bug. Cell minima refer to the whole fitted law. No expected red is waived.

## Scope and calculations

Reviewed library 11729a2a8d056cc18daad3cb9f23375336a16be5 against plans 2ee0659e83be, rev 2 and its prior reviews. Static inspection and independent deterministic integration and probability calculations only. No sample, fit, smoke or study. Paths below are relative to tests/diagnostics/x315_block_noise unless indicated.

This is a single development look at paired log SE movement. Neither a registered primary, efficiency, calibration, coverage or rejection study nor a shipping decision follows. No R comparator, efficiency-bound gate, new targeting remainder, learner claim or sequential look applies. Under guide/studies.md sizing and design rules, R here answers the directional question only. The inherited single n for each law and no folds preserve the owner readings. The two smoke draws per law check mechanics only. No extension, seed filtering or alternative choice of k. A failed test or owner screen requires redesign. Audit any inconsistent transferred H before relying on a favorable result. Preserve all contrary readings.

### Joint calculation

Independent evaluation of analysis.py lines 17–38, 80–139 and the screens in lines 190 onward agrees with tests/unit/test_x315_driver.py lines 15–45. Under normal independent paired draws with mean .020, SD .060, the noncentrality is 4.216370, critical t(159) is 2.350029 and each noncentral-t upper tail is .968128813. Intersection power is at least .936257626 by summing misses. A single true directional null bounds the intersection's false advance by .01 under the t model. The two contrasts share draws. Tail summaries matter outside that model.

The favorable design assumes complete primary and bridge data, parity, no unexplained losses and valid changed pairs with unconditional probability .70. Exact binomial misses at 143 or fewer numeric pairs and 79 or fewer changed pairs are 8.87981e−13 at .99 availability and 3.93148e−8 at .70 change. The conditional sign approximation at 144 valid pairs including zeros is Φ(−4) = .00003167124. Charging all three to each screen, even primary, gives .999968289 per screen and .935877099 jointly. No independence across gates is needed.

As an independent check accounting for zeros, take availability a, change probability r=.70/a given availability, zero shift otherwise and normal changed shifts of mean m=.010/r and variance (.030²+.010²)/r−m². Sum Bin(160,a) over valid counts v meeting the floor and Bin(v,r) over changes c≥80, weighted by Φ(m√c/SD_changed). This explicit favorable model gives .99999109 for complete primary and .99999005 for each other screen at .99. It illustrates compatibility of the assumptions, without predicting fitted changes.

At .95 availability the numeric miss rises to .00286751 and the declared conservative joint estimate is .901467. With SDs .080 and .040 as well, the mechanism power is .790732 each and the joint estimate .530855. At .60 change alone the change miss is .00415792 and the bound falls to .885982. These scenarios make a negative outcome informative. The transfer audit is separate. Even charging three nominal .01 two-sided transfer false alarms by union gives about .905877 at the favorable design, conditional on interval calibration. No 99% simultaneous selection claim follows.

### Laws and truth

I integrated over independent normals by Gauss-Hermite orders 48 and 96, with exact Bernoulli mixing and tensor orders 20 and 40 for multinomial cell counts. Results agreed to the digits shown. Compare tests/unit/test_x315_fits.py lines 18–129 and fits_laws.py lines 30–85.

* Design I uses rejection sampling within Y. Normalize each integrated arm likelihood by its stratum probability. In A=0,1 order expected cases are (403.114,1596.886), controls (1118.297,881.703) or (3354.890,2645.110). EY0=.05181834932, EY1=.13501387440, ATE=.08319552508 and RR=2.60552248713. The weighted logits include the true regressors and the additional band indicators. Cases and controls have different weights in both designs. A within-Y variance mapping has a nontrivial between-stratum term to remove.
* Case-cohort gives (151.414,448.586) cases and (395.098,454.902) selected controls after multiplying control likelihood by expit(−1.1518330349+.8W1). EY0=.09811492243, EY1=.18582220660 and ATE=.08770728417. The 4,000-row cohort, 1,450 expected measured, supports the common regressions and control sampling fits. Declared, parametric and depth-2 regularized boosting routes share the cohort. The sampling mechanism depends on an outcome predictor. Varying inverse probabilities, measured-only truth, sampling errors and first-pass invariance all have content.
* Low, medium, high have expected Y=0 counts (233.944,157.509,327.193) and Y=1 counts (253.743,348.648,178.964). The predictor variance .49 yields means (.52249024,.65287481,.38920213) by one-dimensional integration. Against high the differences are (.13328811,.26367268), RR (1.34246502,1.67746978), OR (1.71718957,2.95165835). The registered truth is numerical Sobol integration (src/cleverly/datasets/synthetic.py lines 1661–70). Keep that reference for descriptive coverage. Sorted codes (1,2,0) differ from probability order. Intercept-only Q omits predictors of both treatment and outcome. Correct multinomial g still allows nonconstant levels and nonzero residual variation.
* Unbalanced treatment share .1888743824 gives 188.874 treated and 811.126 controls. The probability of fewer than 160 treated is .00785849 before any other veto. The 160 threshold concerns carriers, not individual outcome cells. With constant effect 1.5, unit residual variance and lognormal odds moments exp(−1.43), exp(1.57), adding and subtracting √(.5ν²) gives ATE ends (−.376960,3.376960), ATT (−.331435,3.331435) and ATC (−.411252,3.411252). The signed covariance can change each end differently. Keep full unscaled endpoint SEs and separate package limits.
* All logits have pointwise positivity with Gaussian tails. Every minimum exceeds 20. Bounds, effective counts and realized vetoes remain empirical questions. No saturated nuisance or deterministic projection forces a positive screen.

### Controls and streams

No finding. Fixed levels with shape .5 and 80/120 carriers out of 200 yield .8/1.2, pooling yields 1. Constant truth removes both deviations, heterogeneous .4/.6 retains them and .45/.55 posterior splits them equally. In sampled laws Bayes conditional on W,Y cancels ascertainment. The assignment term on fitted levels need not be centered. D(I)−D(p) includes composition and leverage. Decompose before attribution. In ordinary laws q=p deliberately annihilates composition.

On independent population-score partitions the cross terms of the squared centered Bernoulli sum vanish conditional on W,Y and training. The diagonal is exactly the subtracted term. In the two-row fixture the fixed expectation is zero and like-indicator grouping gives 1/8. The transfer intervals are an audit and exploratory witness with no required detection margin. Report unresolved selection on a miss. The within-fit EY1, 80 and other secondary readings likewise have no power gate.

The deterministic controls in tests/unit/test_x315_{mechanism,fits,driver}.py cover weighted reversals, missingness, cap and fallback, first pass, inference scale, covariance, label invariance, membership, 79/80, 143/144, refusals, nonpositive movement and branch substitution. For the support witness K=(20r²+180)²/(20r⁴+180) moves from about 24.66 at r=9 to 180 at r=1.5. A bypass would hide a support change. No screen can be satisfied by all fallback pairs. Empty supported subsets stay explicit.

seeds.py lines 5–33 gives 162×(5×3+1)=2,592 fixed-length keys across both phases, purpose 4 independent of the evaluation draw. The collision check runs before launch (run.py lines 225–228), including the earlier four 40-key ranges. Pairing across settings is intentional. The inherited deterministic learner constants stay fixed. A verified smoke precedes development. Record all 800 development checkpoints and 10 smoke checkpoints separately. The nominal 6,240 development fits and 92 smoke fits exclude auxiliary bound work. Reforecast from smoke before proceeding.
