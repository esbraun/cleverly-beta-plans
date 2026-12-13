# X158-F6: npcausal dose-response regression after part A (triage and fix plan)

Rev 4, 2026-12-11: implementation review amendments (per-pair, boundary, bias/RMSE tables; limits; MSM scope). Rev 2, 2026-12-11: Opus medium review folded in (`review.md`); option 1 replaced by the vanishing cap (option 1b). Card to Eric posted 12-11. Code: cleverly-tmle row branch
`claude/project-thread-gkxxdp` (cc68333e); the run was at the pinned regen commit 6152cce9.

## What failed

The local `dose_response_npcausal` regeneration at 6152cce9 (results on tmle
`claude/x158-f6-regen-results` 04455efb) turned two cells red: cleverly's SE ratio at
`[h=2, a=3.5]` is 0.919 (CI 0.765 to 1.035) and at `[h=2.5, a=3.5]` 0.924 (CI 0.780 to 1.029).
Both fail `se_calibrated`, and the equivalence rows against npcausal fail. Before part A the same
cells read cleanly.

- Empirical SD at a = 3.5 rose from 0.0305 to 0.0368 (h = 2) and 0.0295 to 0.035 (h = 2.5).
- RMSE ratio against npcausal went from 1.026 to 1.235 (upper bound 1.53).
- Replicates that moved by more than one old SE: 45 and 52 of 4,800 at a = 3.5, 15 and 18 at
  a = 2.5. Dropping the five worst, the SD is still about 6% above the old one: a heavy tail, not
  a handful of freak fits.

The dose-response cloud runner (dd0bc4b5 checkpoint, no results) was stopped on this finding.

## Diagnosis

In every bad replicate checked (`diag2.py`), one row in the upper dose tail has a fitted
conditional density 30 to 100 times below the true one (the study's pooled-logistic hazard
learner underfits the tail):

| rep | row | A | z | fitted g | true g |
| --- | --- | --- | --- | --- | --- |
| 12 | 1989 | 3.96 | 2.9 | 1.1e-4 | 4.0e-3 |
| 3073 | 3686 | 2.99 | 2.11 | 2.9e-4 | 2.85e-2 |

That row's score weight `H = w/g` is about 4,136, so it dominates both the numerator and the
denominator of the linear weighted fluctuation `eps = Pn[omega H r] / Pn[omega H w]`, and
`eps ~ r_i / w_i`: the whole curve near that dose is moved by one residual. Rep 12 at a = 3.5
goes from 1.96 to 3.03 (truth about 1.95). The sample Kish of `H` for that pair is about 4; the
node Kish (part B's label input) is about 1,244, so the pair is labelled `supported`.

This is the part A estimator doing what its algebra says (a Hájek-normalised one-step, plan
"The fix, part A"): it gives a single row with a near-zero fitted density the leverage the
one-step gives it. The old fluctuation (covariate `H`, `eps ~ Sum H r / Sum H^2`) put such a row
in the denominator squared and so ignored it. The influence curve shares the same `H`, so the SE
does not see the tail either: the SE ratio drops below one.

## Probe: cap the score weight at a quantile

`probe.py` caps `h_obs` at the 0.999 (and 0.99) quantile of its nonzero values before
`solve_fluctuation` (point only; the IC was not patched). Error against truth, cleverly at
`[h=2, a=3.5]`:

| rep | none | cap 0.999 | cap 0.99 |
| --- | --- | --- | --- |
| 12 | 1.076 | 0.004 | 0.005 |
| 3073 | 0.431 | 0.067 | 0.061 |
| 929 | 0.256 | -0.028 | -0.027 |
| 2696 | 0.213 | 0.075 | 0.069 |
| 1150 | 0.190 | 0.036 | 0.032 |

On ordinary replicates 100 to 105 the 0.999 cap moves the point by 0.000 to 0.010 (one old SE is
about 0.03); the 0.99 cap moves it by up to 0.012. Full logs: `probe_bad.log`, `probe_ok.log`.


## Rev 2: the vanishing cap (option 1b, recommended after review)

The review (`review.md`) rejected the fixed 0.999 quantile: it binds on every fit, tends to a
constant cap, and leaves a bias `E[(H - H_c)(Q0 - Q-hat)]` first order in the outcome error at
every n (the library's own `longitudinal/ratio_trim.py` says so of a binding trim). The rule
adopted instead is a Lindeberg-type cap that binds with probability tending to zero whenever
`E[H^2]` is finite:

- Per cell (pair x stratum), order rows by `|H|` descending and let `s_j = omega_j H_j^2`, each
  row's share of the score's variance. Row `j` is an outlier when `s_j > tau * sum of s over the
  rows below it`; the scan stops at the first row that is not. If any rows were outliers, every
  `|H|` above the first non-outlier's is clipped to it, sign kept (`H w >= 0` stays, so the
  linear and logistic scores stay monotone). `tau = 1`: one row may not carry more of the score
  variance than every smaller row together.
- The capped `H` is used in the fluctuation's score and in the influence curve (with its
  centring), so the SE is the curve of the estimator actually computed. Under finite `E[H^2]`,
  `max_i H_i^2 / sum_j H_j^2 -> 0`, so the cap binds with probability tending to zero and the
  product-rate lemma of part A is untouched.
- Anchor on the rows, not on the node pass's `Pn int w^2/g-hat` as the review preferred: the
  fluctuation is solved once for every quadrature rule before any node pass, and a separate
  density pre-pass would double the node reads. The row rule catches the observed failure (in
  rep 12 the top row carries most of `sum H^2`; sample Kish about 4).
- Binding rows are reported per pair (`PairSupport.capped_rows`). The inference label stays
  `influence_curve`: a binding cap is a finite-sample event of vanishing probability, not a
  fixed trim, so `trimmed_ratio_plugin`'s reasoning (a fixed remainder at every n) does not
  apply. To be confirmed in the implementation review.
- Scope: the dose-response curve's weighted fluctuation (`target_pair`, the tiled estimator
  path). The continuous dose MSM fits covariate `h phi / g` (the old form, `H^2` in its
  denominator), so a single small-density row cannot set its epsilon; its IC does contain
  `H r`. Binding counts on the committed MSM and acceptance seeds decide whether those paths
  take the cap and regenerate, or are declared result-neutral.
- Witnesses: planted 100x-small density row (cap moves the point by less than a bound, no cap
  by more); no-op bitwise when nothing binds; negative-H boundary row; IC built from uncapped H
  fails; per-stratum cap (a pooled cap fails); tiles bitwise equal to `target_pair`.
- Probe before regeneration: `probe2.py` (point and SE with the cap on both) on the bad and
  ordinary replicates; binding counts; then the two studies regenerate and measure the SE ratio.

## Options (Rev 1)

1. **Cap the score weight `H` at its 0.999 sample quantile (recommended).** Applied to `H` in
   both the fluctuation's score and the influence curve, per pair, among rows with `w != 0`, in
   `target_pair`/`solve_fluctuation` and the tiled `_node_pass`/`solve_fluctuation` path held
   bitwise to it. At n = 4,000 this caps about four rows; the cap rises with n, so the trimmed
   mass shrinks like 1/n in rows and the target is the efficient score up to a term that
   vanishes when `E[H^2]` is finite (the part A lemma's condition). Precedent: lmtp truncates
   its density ratios at the 0.999 quantile by default (Díaz et al. 2023; `trim = 0.999`), the
   direct continuous-treatment precedent part A already cites. Scale-free, unlike an absolute
   density floor. The cap and the number of rows it touched go in the pair's diagnostics.
2. **An absolute floor on `g-hat`** (for example the `5 / (sqrt(n) log n)` rule used for
   propensity scores). Not scale-free for a density (its units are 1/dose), so it would trim a
   different share of rows on a rescaled dose. Rejected.
3. **Flag with the sample Kish.** Adding the score-weight sample Kish to the label would mark
   these fits `unsupported` without fixing the estimate, and the dose is well supported: the
   defect is the density fit, not the support. Worth reporting as a diagnostic (it already is:
   `PairSupport.sample_kish`), not as the remedy.
4. **Improve the study's hazard learner tail.** Would clear this study but not a user's learner
   that underfits the same way. Not a library fix.
5. **Revert part A.** Brings back the saturated plug-in shift that X158-F6 found (G1 failures on
   the alarm and registered laws). Rejected.

## What option 1 must re-run

- Both dose-response studies regenerate (npcausal local, dose-response cloud) at a new pinned
  commit, as already planned.
- **Open question for review:** whether the cap also applies to the continuous MSM (its node
  covariate `h phi / g` has the same structure; the MSM regeneration at dd48595 passed every
  cell) and the stratified incremental path, and so whether the MSM regenerates again; and
  whether the floor-60 acceptance study needs a re-check (it used the same estimator; a cap at
  0.999 should move its fits little, but G1 is read at Kish near the floor, where the top rows
  matter most).
- A unit test: a planted row with `g-hat` 100 times too small must move the pair's point by less
  than a stated bound with the cap and by more than it without (deliberate-mutation witness).

## Rev 3: binding scan on the acceptance study's seeds (tmle ad3b1483)

Eric chose the vanishing cap (card, 12-11 15:34Z). `bindscan/bindscan.py 150` fits each acceptance
cell's first 150 declared seeds at ad3b1483 (cap on); every fit where the cap binds is refitted
with the cap off, so the comparison is paired. Raw lines `bindscan/bind150.jsonl.gz`, reading
`bindscan/bind150-reading.txt`.

- The cap binds far more often than "vanishing" suggests at these sizes: on 1,095 of the supported
  pair-fits (about 11% of supported fits with node Kish in [60, 100); the alarm and twin laws, whose
  H is heavy-tailed near the floor by design; contrast 6 and strata 2 fits in all). It binds on
  oracle-density cells too, so it is not only a bad-density catch there.
- Where it binds it moves the point by a median 0.24 SE (max 0.81) and shrinks the SE by a
  median 7% (ratio 0.31-0.99).
- Coverage, paired: 16 fits go from miss to cover, 11 from cover to miss. Band coverage on/off
  (supported fits): [60,80) 0.9308/0.9316, [80,100) 0.9331/0.9328, [100,120) 0.9276/0.9261,
  [180,200) 0.9255/0.9172, >=200 0.9423/0.9426.
- Reading: the floor-60 acceptance verdict does not move; the cap changes band coverage by less
  than the bands' MCSE. (Rev 3 said "in no consistent direction"; that holds for coverage only.
  The point moves consistently toward the truth, Rev 4.) The acceptance study is not regenerated;
  this paired scan is its record at the new commit.

## Rev 4: implementation review amendments (Opus medium, approve with changes)

The implementation review (its findings are summarised here; `review.md` holds the earlier fix
review) confirmed the cap is correct and identical in the score
and the influence curve of both the tiled and untiled paths, kept tau = 1 and the
`influence_curve` label, and accepted the paired scan as the acceptance record on the conditions
below. Tables from `bindscan/bindpairs.py` (`bindscan/bind150-pairs.txt`).

**Record status.** The committed acceptance artifacts (`../acceptance/results.md`, shards
acc-s1..4) were recorded at tmle `dd485959`, before the cap, and stand as amended by this scan at
tmle `ad3b1483` and later (code at `d04af48c`). A fit where the cap does not bind is bitwise unchanged, so the cap moves
the acceptance numbers only through the binding fits, which the scan measures paired.

**Per acceptance pair.** On the 150 scanned seeds the cap binds on up to 25% of a supported pair's
fits (alarm-b up to 43% on pairs with fewer than 10 supported fits). Net flips per pair are 0 to
2 of up to 150 supported fits, so the projected coverage shift is at most about 0.014 on a pair
with 100+ supported fits and pooled about +0.005 (16 gained, 11 lost of 1,095 binding fits); the
per-pair shifts at 150 seeds are single flips, noise next to the per-pair MCSE once read at 6,000
seeds. Full table in `bind150-pairs.txt`.

**Near-boundary pairs** (finding = coverage + 2 MCSE below 0.92):

| pair | acceptance coverage (MCSE) | drop needed for a finding | scan: supported / binding / net flips |
| --- | --- | --- | --- |
| alarm-a-2000 (0.8, 3.88) | 0.926 (0.0049) | 0.016 | 63 / 6 / 0 |
| alarm-a-2000 (1.2, 3.8) | 0.922 (0.0043) | 0.011 | 98 / 21 / 0 |
| alarm-a-2000 (1.2, 3.88) | 0.919 (0.0144) | 0.028 | 8 / 0 / 0 |
| alarm-a-4000 (1.2, 4.05) | 0.922 (0.0092) | 0.020 | 24 / 6 / 0 |
| twin (0.8, 4.0) | 0.926 (0.0252) | 0.056 | 2 / 0 / 0 |

None can cross: crossing needs a net loss of 1-3% of the pair's supported fits, and no
near-boundary pair has a single flip among its binding fits. Pairs whose single-flip projection
looks large (alarm-b (0.8, 4.0) and (1.2, 4.0), 10 and 7 supported fits) are below 10 scanned
supported fits, already read in the 0.92 zone, and do not enter the band rule's verdict beyond
their few fits; the band table in Rev 3 is the verdict-level reading.

**Bias and RMSE against the truth** on binding supported fits (truths from
`../acceptance/truths.py`; bias in units of each fit's capped SE; move toward truth clustered by seed):

| cell | binding fits (seeds) | bias/SE cap on | cap off | RMSE on/off | move toward truth/SE (seed t) |
| --- | --- | --- | --- | --- | --- |
| alarm-a-1000 | 127 (41) | -0.49 | -0.77 | 0.81 | +0.19 (4.7) |
| alarm-a-2000 | 124 (32) | -0.20 | -0.26 | 0.75 | +0.22 (2.7) |
| alarm-a-4000 | 192 (39) | -0.19 | -0.45 | 0.86 | +0.14 (2.0) |
| alarm-a-lin | 124 (32) | -0.21 | -0.25 | 0.78 | +0.18 (2.3) |
| alarm-b | 191 (41) | -0.17 | -0.30 | 0.74 | +0.21 (2.6) |
| alarm-mis-2000 | 124 (32) | -0.13 | -0.26 | 0.75 | +0.24 (2.8) |
| dial | 95 (27) | +0.41 | +0.25 | 0.91 | +0.08 (1.0) |
| twin | 118 (27) | -0.31 | -0.39 | 0.75 | +0.30 (3.3) |

The cap lowers RMSE in every cell and moves the point toward the truth wherever the uncapped
bias is visible: the clipped rows sit in the dose tail, where the uncapped point is pulled low.
On the misspecified-Q cell the cap does not add bias (-0.13 against -0.26 SE).

**Binding vanishes slowly with n** (the reviewer's count over all fits). At (0.8, 3.5) the cap binds on 19, 13 and 9 of 150 seeds at
n = 1,000, 2,000 and 4,000; at (0.8, 4.25) on 56, 39 and 38. This fits a finite E[H^2] with heavy
higher moments (E[H^4] is infinite on the alarm law). The docs state it.

**Limits pinned by tests, documented.** The rule catches one dominating row, or a chain of rows
each dominating everything below it; two bad rows of about the same size (omega H^2 differing by less than the ordinary rows' sum) are not
clipped. Rows are ordered by |H| and tested on omega H^2, so under survey weights a row with a
small weight and the largest |H| can stop the scan above a dominating row. A cell of two carrying
rows of unequal |H| is always flattened (such cells are far below the floor). Each is pinned by a
unit test so a change to the rule is deliberate.

**Continuous MSM: no cap, result-neutral.** The continuous MSM (`msm.py`) fluctuates on
h phi / g with H^2 in the denominator of its epsilon, so one row cannot set its point. Its
influence curve carries H r, so such a row widens the SE (conservative) and cannot shrink an
interval. The regenerated MSM entry (tmle `f8b0f0e9`, all 32 dose cells calibrated) stands; the
MSM takes no cap and is not regenerated for it.
