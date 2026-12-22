**Verdict: amend then implement.** The fixes are right for unclustered fits and for equal clusters, which is what `G42.clustered` licenses. The clustered factor uses the wrong shares on weighted fits, three of the exact tests cannot pass as written, and the clustered matrices have no memory bound.

Counts: 0 blockers, 3 majors, 3 minors, 0 nits.

# X231 plan review 2

Reviewed: plan.md rev 2 (diff `f3740989..e5603743`) against cleverly-tmle `4940e26b`. `S` is `src/cleverly/longitudinal/structural.py`. Settled choices were not reopened. Commands and output are in the last section.

## Fixes

| fix | status |
| --- | --- |
| B1 clustered double count | verified for equal clusters; wrong shares on weighted fits (F1); not exact on unequal clusters (F2) |
| B2 bias theory | verified: exact case, multi-node argument, remainder term, weighted figures 0.766, 0.943, 0.845 |
| M1 rare-cell size | verified: 0.927, 0.978, 0.54, 0.45 and 1e-8 reproduce |
| M2 `bands` | verified: GLM arm gated, spline reported, sizes given; the size rule has a gap (F6) |
| M3 W2, W3, W8 | verified as a plan |
| M4 missing registered studies | verified: both listed |
| M5 weighted and clustered cells | verified as reported cells; no cell or test is both weighted and clustered (F1) |
| m1, m3, m4, m6, m7, m8, m9, nits | verified in the text |
| m2 `check_model` on pure curves | right in sections 3 and 6; section 4 says the opposite (F4) |
| m5 new refusal | listed and coded; scope and fixtures need work (F5) |

## Majors

**F1. On a weighted clustered fit the factor uses the wrong shares.** Section 2 says `s_g` is a row share, "not weights, because `_estimates` passes no centring". `_estimates` ends with `restamp_cluster_reference(estimates, _cluster_reference(data), ...)` (`S:2684`). `_cluster_reference` passes `weights=data.weights` on a weighted fit (`estimator.py:5494`), so `_restamped_variances` (`influence.py:878`) recomputes the variance with weight shares and stores them as `centring`. The bands read that field too (`_band_centring`, `multiplier.py:822`). On a real fit with 45 clusters and cluster-level weights:

- the reported variance equals the weight-share variance exactly, and is 1.0277 times the row-share one;
- the planned row-share factor leaves the reported variance at 1.0303 times `sum S_g^2 / n^2`; a weight-share factor leaves 1.0003.

The error grows with the gap between the two shares. These fits read `experimental`, so no supported claim breaks, but the number and the plan's statement are wrong.
*Remediation:* use `_centring_shares(cluster, data.weights if data.is_weighted else None, J)`, the mass `ClusterReference.centring` returns. Correct section 2 and the section 3 row. Add a test on a weighted fit with unequal clusters that compares the reported variance, `covariance()` and band terms through the whole fit, not through `influence_variance` alone. A row-share factor must fail it.

**F2. Three "exact" tests are false as written.** Each would fail for a correct implementation, and the likely repair is a looser tolerance that also hides a real error.

- *Unequal clusters.* The factor cancels `1/(1 - s_g)` but not the re-centring. The library sums `(f_g S*_g - s_g sum_h f_h S*_h)`, and `sum_h f_h S*_h` is not zero after the correction. So the result is not `sum_g IC*_g IC*_g'/n^2`. Exact expected variance over truth with `V_g = M_g V`:

  | design | shipped | with the factor |
  | --- | --- | --- |
  | 20 equal | 1.0000 | 1.0000 |
  | 16 of 10, 4 of 60 | 1.0603 | 1.0053 |
  | 9 of 10, 1 of 60 | 1.1786 | 1.0766 |
  | 4 of 10, 1 of 60 | 1.5556 | 1.3974 |
  | 20 equal, thin cell in 6 clusters, 5:1:1:1:1:1 | 0.7368 | 0.9984 |
  | 200 equal, same thin cell | 0.7035 | 0.9998 |

  No per-cluster multiplier can remove the residual, because the re-centring always projects out the direction `s`. The error is small, and it is upward on every dense design here.
- *Unclustered unbiasedness "to 1e-12".* `influence_variance` uses `ddof=1`. On a 6-row cell with n = 40 the expected reported variance is 1.02562 V, which is n/(n - 1).
- *HC2 identity.* The reported variance is n/(n - 1) = 1.02564 times HC2 with leverage `z^2/z'z`, and 0.9961 times HC2 with the full hat matrix that includes the intercept.

*Remediation:* say in section 2 that the factor cancels the leverage divisor, is exact at equal shares with a zero-sum corrected curve, and leaves a re-centring term otherwise; give the table above. Test the unscaled sum of squared corrected totals against `sum V_g` at 1e-12. Test the reported variance against its own closed form, which includes n/(n - 1) and the re-centring. Name the HC2 leverage: the slope's, after the treatment is residualized.

**F3. The clustered matrices have no memory bound.** The unclustered path is T x T per row. The clustered path is a P x P matrix per cluster, and `M_g` needs `A_i'D_i` summed over rows. The guard's calibrated range reaches P = 90 and n = 300,000 (`STRUCTURAL_RANGE`). At T = 8 it predicts 2.11 GB. One `J x P x P` array takes 9.72 GB with two-row clusters, and Denman-Beavers holds several. The plan says only "count the new arrays". No term of `draw_terms` scales as `n T^2` or `J P^2`, and the calibration records have neither array, so the guard would admit a fit that exhausts memory. The kept record also grows: with 3 coefficients and 8 regimens, from 15 to 27 vectors per repeat.
*Remediation:* process clusters and rows in fixed-size blocks, so the root's memory does not grow with J or n. State the block size. Add the pure psi, `mu0` and level curves to both `kept` terms. Rerun `structural_run.py` and `structural_fit.py` with clustered records, and refit `DRAW` and `BAND`.

## Minors

**F4. Section 4 contradicts section 3 on `check_model`.** One bullet says it "returns today's statistic bit for bit". The next says "bands and `check_model` read the corrected curves", which is left over from rev 1. The specification is also short: `check_model` reads structural curves in two places, the difference (`S:4327-4334`) and the scale in the rank rule (`S:4341-4350`). Further splits come from `self._refit(folds).estimates`, which would hold corrected curves.
*Remediation:* delete `check_model` from the second bullet. Name both read sites and take each split's pure contrast from a `StructuralRepeat`, including `_refit(folds).repeats[0]`. Name the new fields. Test bit equality on a one-split, a repeated and an in-sample fit. `save()` needs no migration code under the compatibility rule; add the fields to a round-trip test.

**F5. The new refusal removes point estimates that need no interval, and its tests can pass on another refusal.**

- Two clusters, `n_folds=1`, and a feature carried by one cluster return a point estimate today with status `no_cluster_variance_plugin`. The refusal's reason, "its interval has no residual to read", does not apply there.
- A 0/1 feature carried by one row, or by a 10-row cluster, already meets the missing-level or floor refusal. A 40-row cluster under five folds meets the training-fold refusal. A test that expects only a `DataError` therefore passes without the new code.
- The rule is reachable: a feature equal to 1 on one cluster and about 1e-6 elsewhere fits today with status `influence_curve` and an eigenvalue of 1.0000000000.

*Remediation:* refuse only when the status supplies an interval; otherwise keep the pure curve as the diagnostic. Use the near-zero feature for the cluster test, and a high-leverage row whose treatment model does not separate for the row test. Match the new text.

**F6. The size rule is incomplete.** It has no upper limit on R and no source for two of its inputs.

- One target at 0.942 needs R = 210,000, and at 0.9415 needs 370,000. The stop rule does not catch these: with 28,000 pooled fits it fires only at 0.9414 or below.
- "Pooled pilot values" do not exist for `bands` or for the SE ratios. My projection from the committed draws gives the 12 GLM `bands` cells a joint SE-ratio pass probability of 0.941 at 6,000 fits, with coverage near 1. All cells together are then about 0.87 at R = 60,000 and 0.91 at 70,000. So 0.90 is reachable, but not at the stated minimum, and raising R in the rare cells can never lift the total above 0.941.

*Remediation:* cap R (for example 120,000) and return to review above it. Name the `bands` projection as the input for those cells. Raise them to 10,000 fits, where their joint value is 0.998.

## Checks with no finding

- **Cancellation at equal shares.** The library gives `J/(J - 1) [sum T_g^2 - (sum T_g)^2 / J]/n^2`. With `T_g = (1 - 1/J) sqrt(J/(J - 1)) S*_g` this is `[sum S*_g^2 - (sum S*_g)^2 / J]/n^2`. On unequal shares `(J - 1)/J` cancels the same way, up to F2.
- **One factor for three uses.** `influence_covariance` and `band_scores` call the same `_centring_shares` and `_leveraged_sums`, so one factor serves all three once F1 is fixed.
- **Factor on the psi part only.** Coherent for levels and contrasts. On five designs the reference mean reads 0.947 to 1.042 and the level 0.992 to 1.044 with the factor, against 0.791 to 1.045 and 0.992 to 1.051 shipped.
- **Clustered df and statuses.** The rule is unchanged. It reads the corrected curve through the within-cluster correlation, as the unclustered rule does. The dominance check reads shares, not the curve, so statuses do not move.
- **Correlated thin clusters.** Nine thin rows placed at random, within-cluster correlation 0.3: 0.988 to 1.000 over 18 draws. One harder draw, 200 unequal clusters, reads 0.954 against 0.795 shipped.
- **Bias theory.** With `V_i = M_i V`, the bracket is `(I - M_i) V_i` and the root returns `V_i`. The stated remainder is the first-order term. Audit-type designs give 1.000 and the small dense one 1.021.
- **Does choosing R after a pilot compromise the study?** No. The gate is fixed, the pilot draws are excluded, and a target truly at 0.94 passes with probability at most 0.005 at any R. The stop rule can only end the study early.
- **Does the rule work?** Yes. In simulation the six rare targets pass jointly with probability 1.00 at a true 0.946 or above, 0.989 at 0.945 and 0.932 at 0.944. False stops are 0.6% at 0.945.
- **`dense` at 20,000.** Coverage passes with probability near 1 at the pilot's 0.947 to 0.955.

## Commands

Run in `/tmp/x231-review2` with the repo venv and one BLAS thread. Output is abridged to the numbers quoted. "Review" is `rows/X231/pilot/review`.

| command | output |
| --- | --- |
| `python wclus.py` (F1) | weighted: `centring set: True`, `reported var/row-share var 1.0277`, `reported/weight-share var 1.0`; `row-share factor 1.0303`, `weight-share factor 1.0003` |
| `python exact.py` (F2) | the F2 table |
| `python hc2.py` (F2) | `1.0256410 n/(n-1) 1.0256410`; full hat `0.9961487`; `E reported/V 1.0256216`, plain sum `1.0` |
| `python mem.py` (F3) | n 300,000, T 8, P 90: predicted `2.11`, singleton clusters `19.44`, two-row clusters `9.72`; kept vectors `15`, after `27` |
| `python refuse.py` (F5) | near 0: missing-level refusal (row), floor refusal (cluster); cluster near 1e-6: `fits, status influence_curve, largest eig M 1.0000000000` at 1 and 5 folds |
| `python withheld.py` (F5) | `J 2 folds 1 fits blip[A1:1:C] no_cluster_variance_plugin`; `J 10 folds 5 DataError the training rows of fold 3 ...` |
| `python sz.py` (F6) | smallest R for 0.90: 60,000 at 0.945 and 0.944, 100,000 at 0.943, 210,000 at 0.942, 370,000 at 0.9415; stop edge `0.94143`; rare joint `0.93` at 60,000, `0.965` at 70,000; `bands` SE-ratio joint `0.941` at 6,000, `0.998` at 10,000; false pass at 0.94 `0.0049` to `0.0050` |
| `python assure.py` | joint pass given a run `1.0, 1.0, 0.989, 0.932` at truths 0.9475, 0.946, 0.945, 0.944; stops `0, 0.0005, 0.0055, 0.0325` |
| `python level.py`; `lev2.py` | level and reference-mean ranges; thin-cluster range |
| `python pilot/size.py` | `60000 plug-in joint 0.927 predictive joint 0.453 at .945 0.978 .937 9.99e-09`; `30000 plug-in joint 0.536` |
| `python pilot/cl2.py` | the section 2 cluster table, all entries equal; largest error `0.0111` |
| `python review/weights.py`; `theory.py` | `n 243 ... mean,min 0.766 0.626 ... 0.943 0.845`; `1.0207` at n = 60, `1.` on the audit designs |
| `python review/bands.py` | the projected ratios and limits that `sz.py` reads |

The `bands` figures are projections, not refits: they widen each committed interval by `(1 - 1/k_eff)^{-1/2}`, which is too much for the balanced law. I ran no repository test.

## Remediation (plan rev 3, 2026-12-22)

All adopted, none rejected.

| finding | section changed |
| --- | --- |
| F1 | 2 and 3: centring shares of the reported variance; whole-fit test in 4 |
| F2 | 2 (re-centring term and table), 4 (plain sums exact, reported variances against their closed forms, HC2 leverage named) |
| F3 | 3, memory row; 4 |
| F4 | 3 (`pure_curves`, both read sites, refits), 4 |
| F5 | 1, 3, 4 |
| F6 | 5: cap at 120,000, named inputs, `bands` at 10,000 |
