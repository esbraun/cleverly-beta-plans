# X151-F5 D6 declaration: a clustered-only correction for D5's finding A

D6 is a fresh, declared run. It tests whether a clustered-only correction removes the
shortfall that D5 found in clustered fits whose cluster factor count is below the floor
([../d5/result/result.md](../d5/result/result.md), "Diagnosis by group", A). It changes nothing
for unclustered fits: the iid rule stays as D5 selected it (b = 0, F = 20, F_is = 160).

Code: [d6cells.py](d6cells.py) (cells, arms, cost), [d6.py](d6.py) (runner),
[d6_select.py](d6_select.py) (the selection), [test_d6_select.py](test_d6_select.py),
[precheck.py](precheck.py) with [precheck-output.txt](precheck-output.txt). The library is
cleverly-tmle `606979f13b` (branch `claude/project-thread-rnoq4v`, on top of `7985598c28`). It adds
three constants, `CLUSTER_ARM_ALLOWANCE = 0.0`, `CLUSTER_ARM_TRANSFER = True` and
`CLUSTER_ARM_LABEL = False`, each marked with a TODO that cites D6. At these defaults the shipped
interval is D5's interval, and `d6.py` refuses to run if any default differs (`_defaults_check`).
The runner pin is `RUN=` in [runner-brief.md](runner-brief.md). It stays unset until the design
review has read this file.

## What was viewed before this declaration

D5's units and result were read, including the numbers that motivate D6:

- In L0.02_id, the c_fac < F stratum covers 0.918 for the ATE and 0.906 for EY1. The unclustered
  twin covers 0.942 and 0.934.
- L0.03_id shows the same sign.
- The ATT30_id cells show no shortfall.
- Placing the t quantile at max(c_fac - 1, 1) moved EY1 only to 0.913.
- A global b = 4 closed the gap.

The candidates below follow from the t expansion and from the counts the library already
computes. No constant was tuned to those numbers: A2's allowance is kappa = 2.42, which is not
b = 4, and A1 is the arm closest to the df-at-c_fac reading that D5 saw fall short. The OC
forecast is the only step that reads D5's coverage, and it is labelled conditional. The D6 run
draws only new seed streams.

## Theory: the candidates

Under D5's rule, a supported estimate's variance is multiplied by
m = 1 + (2 + b + a_cl) / max(c_fac, 1.01), and its t reference uses df = max(c_lab - 1, 1). D6
varies only a_cl, the clustered term. The df cap does not depend on a_cl.

A cluster-robust variance is a sum over clusters. For one arm, its effective degrees of freedom
are about that arm's cluster-share count c_fac (Satterthwaite on cluster-level scores), not the row
count. For large nu, t_{0.975,nu}^2 = z^2 (1 + kappa / nu + O(nu^-2)), where
kappa = (z^2 + 1) / 2 = 2.4207. `test_d6_select.py` checks this expansion against scipy. So a
variance shortfall of a t reference at nu is, to first order, an additive kappa / nu in m. The arms,
in selection order:

| arm | constants (allowance, transfer, label) | a_cl | reading |
| --- | --- | --- | --- |
| A0 | 0, -, off | 0 | The D5 rule. Also the mutation control. |
| A1 | kappa, transfer, off | kappa max(0, 1 - c_fac / r_fac) | **Transfer.** The iid rule already prices the row factor count r_fac. A1 adds only the first-order t term for the loss from rows to clusters: kappa (1/c_fac - 1/r_fac) in m. |
| A2 | kappa, no transfer, off | kappa | **Bracket.** The full first-order term at c_fac. It counts the t term once more than A1, so it is the conservative end of the first-order family. |
| T | 0, -, on | 0 | **Twin label.** A0's interval. The sparse-arm status is added when `clustered & c_lab >= F & c_fac < F & const_cl == 0`, so these fits leave the supported set. |

Every term is zero unless the treatment varies within clusters (`ArmCount.varies_within_clusters`).
When the treatment is constant within clusters, the cluster and row counts coincide and no
transfer exists. ct_equal100 checks this case.

- r_fac is the library's `row_factor_count`: the minimum over factor arms of the row share. c_fac
  is the minimum of the cluster shares. The two minima are taken independently.
- For the ATT, the label count is the pooled count and the factor count is the control block, as in
  D5.

An allowance keeps fits estimable that the twin label refuses. D5's recommendation therefore
prefers an allowance when both reach the bar, and the selection order encodes that preference.

## Cells

There are 26 cells, all from D3/D5 with D5's truths:

- the 12 clustered sparse cells (`STRATUM`: L0.01-L0.12, mix6 and ATT30_0.7/0.8/0.85, `_id`);
- their 12 unclustered twins (`_noid`);
- the clustered controls iid_equal100 (treatment varies within clusters) and ct_equal100
  (treatment constant within clusters).

The runs are sized by the stratum fits that the gate reads (CP99 note: 1200-2000 fits per band; the
section 7 boundary rows use 8000). The near laws L0.02-L0.05 and ATT30_0.7/0.8/0.85 get R = 10000.
The others get R = 4000. Units hold 250 replicates. The outcome-blind sizing
([precheck-output.txt](precheck-output.txt)) expects these c_fac < F stratum fits:

- L0.02_id ATE/EY1: about 5400;
- L0.03: about 2200;
- the ATT30 ATE/EY1: 5200-5800;
- mix6: about 880.

The other laws have few or no stratum fits, and their rows read as small.

## The rules (`d6_select.py`)

These are fixed before the run. The thresholds are D5's and are not changed.

1. **Per cell (D5 rule 1', E4).** Run per arm, on the 14 gated clustered cells (STRATUM plus
   CONTROLS_CL). Bands: [F, 2F), [2F, 4F), [4F, inf), [F, 4F/3) and c_fac < F. Any band of at least
   200 fits gives binom.cdf(x, n, 0.935) and the SE-ratio test. Holm at 0.01 over all of them.
2. **Pooled (D5 rule 2').** Run per group (contrast, arm mean, ATT). Pooled bands are merged
   top-down under 400. Holm at 0.01 over binom.cdf(x, n, 0.95). Every merged band's CP99 lower end
   must be at least 0.92, and the near-floor band's too when it holds at least 2000 fits.
3. **Per-law twin.** Run for each of the 34 (law, estimand) pairs. Compare the stratum (`_id`
   supported fits with c_fac < F, const_cl = 0, not dropped by T) with the twin (`_noid`
   supported fits, weighted to the stratum's c_lab bins, D5's `twin_stat`). The test is
   p = Phi(d / se) for H0: d >= 0, with Holm at 0.01 over the 34. This replaces D5's pooled twin
   test, which diluted the effect over 12 cells. The pooled statistic is reported only.
4. **Controls.** Of each clustered control estimand's A0-supported fits, at least 99% stay
   supported under the arm. Only T can fail this rule.

**Selection.** The selection takes the first arm (A0, A1, A2, T) that passes rules 1-4 with no
unresolved group.

- **A0 passes.** Finding A did not replicate on the fresh stream, and nothing ships.
- **A1 or A2 passes.** Ship `CLUSTER_ARM_ALLOWANCE = kappa`, with `CLUSTER_ARM_TRANSFER` set to
  True for A1 and False for A2.
- **T passes.** Ship `CLUSTER_ARM_LABEL = True`.
- **No arm passes (rule 6').** Nothing ships, and D6 is not rerun with other constants. Finding A
  stays a documented limit with its filed blocker (plan section 7). The plan returns to review with
  the per-arm readings.

D5's filing rule (4') is reported at the selected arm, or at A0.

**Defects, not outcomes.** Each of these is a SystemExit, and none of them is a selection:

- a parity violation in any row;
- any arm differing from A0 on an unclustered cell or on ct_equal100;
- T's new label differing from the twin label among supported fits;
- missing, extra or duplicate units, or provenance that does not match `RUN`, the cleverly commit
  and the seed `x151-f5-d6`.

## Mutation controls and witnesses

`d6.py` builds each arm by calling the library's own `with_arm_leverage` on the recorded fit, under
that arm's constants. Every arm is checked against `apply_leverage` at the counts and the term that
`d6.py` computes independently, to 1e-12. The shipped interval must equal A0's exactly.

`test_d6_select.py` covers these cases:

- **Allowance dropped.** Monkeypatching `cluster_arm_allowance` to 0 must produce violations, and
  A2 must collapse onto A0. The test fails if it does not.
- **Real L0.02_id fits.** The widths order A2 > A1 > A0, and allow_A2 = kappa. allow_A1 matches
  its formula and is positive. T labels exactly the twin label, with a witness on both sides.
- **Real L0.02_noid and ct_equal100 fits.** Every arm equals A0.
- **Synthetic selections.** They reach A2, T, rule 6' through T's control cost, and A0 as "did
  not replicate". A per-law rejection is shown where the pooled bound would not reject, and the
  defect exits are exercised.

## Outcome-blind precheck (stream `x151-f5-d6-oc`, placeholder outcomes)

The precheck ran 300 replicates a cell (7800 fits, 0 errors).

- **The term in the stratum.** On the near laws the median A1 term is 0.64-0.86. Median width
  relative to A0 is x1.016-1.022 for A1 and x1.06 for A2.
- **Gated expected fits (supported / stratum).** Contrast 88120 / 25893, arm mean 178127 / 25733,
  ATT 7973 / 107.
- **T's control cost.** T labels 8 of 298 supported iid_equal100 ATT fits (kept share 0.973 against
  the 0.99 bar). Before any outcome, T is expected to fail rule 4. It stays in the run because the
  plan names it and the run measures its coverage at no extra cost.

## OC forecast (exploratory, conditional on D5)

**Method.** A plug-in that treats D5's viewed units at `9daf50e223_a8e33bfe54` as the truth. The
arms are emulated by scaling the half-width by sqrt(m_k / m_0) at df_c, resampled to D6's R. 60
simulated runs, bootstrap 200.

**If D5's per-fit coverage were the truth:**

- P(pass) is 0 for A0, 0 for A1, 0.17 for A2 and 0 for T.
- The selection is rule 6' with probability 0.83, and A2 with 0.17.
- **A2's failures.** It fails the per-law twin in 0.83 of runs. The pairs behind those failures are
  L0.03/EY1 (0.55), L0.02/EY0 (0.47) and L0.04/EY1 (0.20). It fails the pooled arm-mean [F, 2F)
  band at 0.95 in 0.20 of runs.
- **A1's failures.** It fails rules 1-2 and the twin almost surely, which matches D5's df-at-c_fac
  reading.
- **T's failures.** It fails rule 4 always. It also fails rules 1-2 on clustered near-floor bands
  with c_fac >= F, for example ATT30_0.8 EY1 [F, 4F/3).

**Caveat.** The plug-in turns D5's small-n noise into truth. The L0.02 EY0 stratum held about 86
fits and L0.03 EY1 about 375. That makes the forecast pessimistic on exactly the pairs that sink A2.
A forecast of rule 6' is therefore a plausible outcome, not a defect of the design.

## Cost

- 188000 fits.
- Budget: 11.5 CPU-h at 0.22 s a fit. The smoke measured 0.12-0.26 s, mean about 0.17, which gives
  about 9 CPU-h.
- 4 shards of 188 units and 47000 replicates, 2.87 CPU-h each at the budget rate. That is about
  45-60 min of wall time per shard on 4 cores, plus setup.

## Questions for the design review

1. **Interval-shape confound.** Clustered fits use identity-scale t intervals, while the `_noid`
   twins use mover / range-logit intervals. The per-law twin difference therefore mixes the count
   effect with the interval shape.
2. **Strictness at large n.** The pooled 0.95 bar with Holm is strict at these sizes, and so is the
   twin H0: d >= 0. Either can reject a true 0.94.
3. **Residual shortfall outside the stratum.** The OC shows T failing on bands with c_fac >= F. That
   suggests finding A is broader than c_fac < F, which no arm here addresses.
4. **Ungated twins.** The `_noid` cells are not gated. They feed rule 3 only.
5. **Control share redefined.** Rule 4 is now an incremental share among A0-supported fits, not
   D5's absolute share.
6. **Documentation not updated.** The library's `docs/technical-reference/inference.md` does not
   yet describe the three constants. That waits for the selection.
7. **A1 and the viewed reading.** A1 is close to the df-at-c_fac reading that D5 viewed.

## After the run

Run `python d6_select.py select` on the complete key. If an arm is selected, set its constants on
the tmle branch, remove the TODOs and document them in `inference.md`. Under rule 6', file the
readings and keep the blocker.
