# X151-F5 D6 declaration: a clustered-only correction for D5's finding A

D6 is a fresh, declared run. It tests whether a clustered-only correction removes the
shortfall that D5 found in clustered fits whose cluster factor count is below the floor
([../d5/result/result.md](../d5/result/result.md), "Diagnosis by group", A). It changes nothing
for unclustered fits: the iid rule stays as D5 selected it (b = 0, F = 20, F_is = 160).

Code: [d6cells.py](d6cells.py) (cells, arms, cost), [d6.py](d6.py) (runner),
[d6_select.py](d6_select.py) (the selection), [test_d6_select.py](test_d6_select.py),
[precheck.py](precheck.py) with [precheck-output.txt](precheck-output.txt). The library is
cleverly-tmle `f07a51ada9` (branch `claude/project-thread-rnoq4v`, on top of `7985598c28`). It adds
three constants, `CLUSTER_ARM_ALLOWANCE = 0.0`, `CLUSTER_ARM_TRANSFER = True` and
`CLUSTER_ARM_LABEL = False`, each marked with a TODO that cites D6. At these defaults the shipped
interval is D5's interval, and `d6.py` refuses to run if any default differs (`_defaults_check`).
The runner pin is `RUN=` in [runner-brief.md](runner-brief.md). It stays unset until a confirming
review has read this file.

This version applies the design review ([design-review.md](design-review.md), at `606979f13b`):

- rules 1-2 gate only the c_fac < F stratum, with a guard against new rejections elsewhere (A);
- a fourth candidate, A3 (B);
- a twin margin delta = 0.015 (C);
- the OC re-run with shrinkage (D);
- the wording fixes (F).

`f07a51ada9` differs from `606979f13b` only in the TODO comment, which now names A3. Constants and
behaviour are unchanged, so the outcome-blind sizing stands.

## What was viewed before this declaration

D5's units and result were read, including the numbers that motivate D6:

- In L0.02_id, the c_fac < F stratum covers 0.918 for the ATE and 0.906 for EY1. The unclustered
  twin covers 0.942 and 0.934.
- L0.03_id shows the same sign.
- The ATT30_id cells show no shortfall.
- Placing the t quantile at max(c_fac - 1, 1) moved EY1 only to 0.913.
- A global b = 4 closed the gap.

The candidates below follow from the t expansion and from the counts the library already
computes. No constant was tuned to those numbers. A1 and A2 use kappa = 2.42. A3 uses 4, the top
of D5's pre-declared b grid (`d5cells.BS = (0, 1, 2, 3, 4)`), applied to clustered fits only. A3 is
relevant because of the disclosed b = 4 reading, and it was added for that reason (review B). It is
a grid point, not a fitted value. A1 is the quantile-free version of the df-at-c_fac reading that
D5 saw fall short, and it is weaker (Q7). The OC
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
| A0 | 0, -, off | 0 | **Null arm.** The D5 rule. It may pass, which reads as "did not replicate". |
| A1 | kappa, transfer, off | kappa max(0, 1 - c_fac / r_fac) | **Transfer, the theory arm. Expected to fail.** The iid rule already prices the row factor count r_fac. A1 adds only the first-order t term for the loss from rows to clusters: kappa (1/c_fac - 1/r_fac) in m. |
| A2 | kappa, no transfer, off | kappa | **Bracket.** The full first-order term at c_fac. It counts the t term once more than A1. |
| A3 | 4, no transfer, off | 4 | **Wide bracket.** The top of D5's b grid, on clustered fits only. |
| T | 0, -, on | 0 | **Twin label. Measured, not expected selectable.** A0's interval. The sparse-arm status is added when `clustered & c_lab >= F & c_fac < F & const_cl == 0`, so these fits leave the supported set. |

**Why A1 is expected to fail (review B).** At (c_fac, r_fac) = (17, 23), A1 widens the interval by
x1.0165. The df-at-c_fac reading that D5 viewed widens it by x1.0222 and reached only 0.913. The
first-order term also understates t^2 at these nu: t^2/z^2 is 1.170 against 1 + kappa/16 = 1.151.
The transfer further assumes that t(r - 1) is the row Satterthwaite df, which plan section 6b.2
does not claim. A1 stays in the run because it costs nothing.

**What the theory fixes and what it selects.** The order 1/c_fac is derived: the cluster leverage
bias -1/vs_cl and the noise of the cluster-summed variance both scale with it. The constant is not
derived. As with D5's b ("the order is derived, the size 2 + b is selected"), D6 selects the size.
It takes the smallest passing arm in the order A1, A2, A3, which bounds over-coverage as D5's b grid
did. At c_fac = 17, A2 widens the interval by x1.062 and A3 by x1.100.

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

D5's full rules 1' and 2' (all bands, below) are evaluated per arm on the 14 gated clustered cells
(STRATUM plus CONTROLS_CL). Bands: [F, 2F), [2F, 4F), [4F, inf), [F, 4F/3) and c_fac < F. The
gate reads only the c_fac < F part of them (review A). The rest is the guard, and is otherwise
report-only.

1. **Per cell, gated (D5 rule 1', E4).** Every c_fac < F band of at least 200 fits gives
   binom.cdf(x, n, 0.935) and the SE-ratio test. Holm at 0.01 over those tests only.
2. **Pooled, gated (D5 rule 2').** Each group (contrast, arm mean, ATT) pools its c_fac < F bands
   into one band. A pooled band of at least 400 fits is tested: Holm at 0.01 across groups over
   binom.cdf(x, n, 0.95), and its CP99 lower end must be at least 0.92. A smaller pooled band is
   reported as "small", and is neither tested nor blocking. That applies to the ATT group, which
   is expected to hold about 107 stratum fits. Under D5's merge rule such a band is "unresolved"
   and would fail every arm, so the review's "one pooled band per group" is read as one tested
   band per group that reaches D5's pooling minimum.
   **Scope of the claim (confirming review).** The clustered ATT stratum (iid_equal100's ATT fits
   with c_fac < F) is therefore tested by no rule: its per-cell band is under 200 fits, its pooled
   band is under 400, and rule 3 has no ATT pair. A selected A1-A3 widens these fits, so they are
   covered no worse than under D5's rule, but D6 makes no claim that the arm fixes them. The result
   reports their coverage per arm and states this limit.
   **Guard.** An arm fails if D5's full rules 1'-2' reject anywhere outside the c_fac < F bands of
   rule 1 where A0 does not also reject. A rejection is matched by rule, cell and estimand or
   group, band and test. A1-A3 only widen the same fits, so the guard binds on T's change of
   composition. A0's own rejections outside the stratum belong to D5's rule, not to the arm, and
   are filed under rule 4'. The full rules' outcome is reported for every arm.
3. **Per-law twin.** Run for each of the 34 (law, estimand) pairs. Compare the stratum (`_id`
   supported fits with c_fac < F, const_cl = 0, not dropped by T) with the twin (`_noid`
   supported fits, weighted to the stratum's c_lab bins, D5's `twin_stat`). The test is
   p = Phi((d + delta) / se) for H0: d >= -delta, with delta = 0.015 and Holm at 0.01 over the 34.
   This replaces D5's pooled twin test, which diluted the effect over 12 cells. The pooled
   statistic is reported only.
   **Why delta = 0.015 (review C).** delta = 0.95 - 0.935 is E4's own tolerance: the pooled bar
   less the per-cell bar. Rule 1 already gates the stratum absolutely at 0.935. Without the margin,
   a stratum at 0.935 against a twin at 0.95 (d = -0.015) is rejected with probability 0.56 at
   5400 fits, which makes the twin rule stricter than E4. With the margin, A0's disclosed
   d = -0.029 is still rejected in about 0.36 of runs at 5400 fits.
4. **Controls.** Of each clustered control estimand's A0-supported fits, at least 99% stay
   supported under the arm. Only T can fail this rule.

**Selection.** The selection takes the first arm (A0, A1, A2, A3, T) that passes rules 1-4 and the
guard.

- **A0 passes.** Finding A did not replicate on the fresh stream, and nothing ships.
- **A1 or A2 passes.** Ship `CLUSTER_ARM_ALLOWANCE = kappa`, with `CLUSTER_ARM_TRANSFER` set to
  True for A1 and False for A2.
- **A3 passes.** Ship `CLUSTER_ARM_ALLOWANCE = 4.0` and `CLUSTER_ARM_TRANSFER = False`.
- **T passes.** Ship `CLUSTER_ARM_LABEL = True`. Rule 4 makes this unexpected (see the precheck).
- **No arm passes (rule 6').** Nothing ships, and D6 is not rerun with other constants. Finding A
  stays a documented limit with its filed blocker (plan section 7). The plan returns to review with
  the per-arm readings.

D5's filing rule (4') is reported at the selected arm, or at A0. A0's full-rule rejections outside
the stratum are listed with it.

**Defects, not outcomes.** Each of these is a SystemExit, and none of them is a selection:

- a parity violation in any row;
- any arm differing from A0 on an unclustered cell or on ct_equal100;
- T's new label differing from the twin label among supported fits;
- missing, extra or duplicate units, or provenance that does not match `RUN`, the cleverly commit
  and the seed `x151-f5-d6`.

## Mutation controls and witnesses

A0 is the null arm, not a mutation control. The mutation controls are the dropped-allowance
monkeypatch and the parity checks.

`d6.py` builds each arm by calling the library's own `with_arm_leverage` on the recorded fit, under
that arm's constants. Every arm is checked against `apply_leverage` at the counts and the term that
`d6.py` computes independently, to 1e-12. The shipped interval must equal A0's exactly.

`test_d6_select.py` covers these cases:

- **Allowance dropped.** Monkeypatching `cluster_arm_allowance` to 0 must produce violations, and
  A2 must collapse onto A0. The test fails if it does not.
- **Real L0.02_id fits.** The widths order A3 > A2 > A1 > A0, allow_A2 = kappa and allow_A3 = 4. allow_A1 matches
  its formula and is positive. T labels exactly the twin label, with a witness on both sides.
- **Real L0.02_noid and ct_equal100 fits.** Every arm equals A0.
- **Synthetic selections.** They reach A2, A3, T, rule 6' through T's control cost, and A0 as "did
  not replicate". A per-law rejection is shown where the pooled bound would not reject, and the
  defect exits are exercised.
- **Gate, guard and margin (review A and C).** 30000 unchanged c_fac >= F fits at 0.944 fail D5's
  full rules for every arm, yet A3, which fixes the stratum, passes and is selected. An arm that
  creates a new rejection outside the stratum (T, with the stratum at 0.99) fails on the guard
  alone. A twin difference of -0.01 at 20000 fits is not rejected, but it is rejected when the
  margin is set to 0; -0.03 is rejected.
- **The library (`tests/unit/test_arm_leverage.py`).** A clustered fit's interval equals the exact
  leverage interval for each of A1, A2 and A3.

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
simulated runs, bootstrap 200, under the amended rules ([precheck-output.txt](precheck-output.txt)).
The forecast from the previous version (rule 6' 0.83, A2 0.17) read the unamended rules, and this
one replaces it.

**Plug-in.** If D5's per-fit coverage were the truth:

- P(pass) is 0 for A0, 0 for A1, 0.70 for A2, 0.88 for A3 and 0 for T.
- The selection is A2 with probability 0.70, A3 with 0.18, and rule 6' with 0.12.
- A0 and A1 fail the gated rules always (L0.02_id ATE and EY1 c_fac < F).
- A2 fails the gated rules in 0.15 of runs and the twin in 0.18. A3 fails only the twin, in 0.12
  (L0.02/EY0).
- T fails the guard and rule 4 always.
- The guard never fires for A1-A3.

**Shrunk (`--shrink`).** Each (law, estimand) stratum's A0 coverage is shrunk toward its law
family's c_fac-binned coverage by a beta-binomial (method in `precheck.py`). The method-of-moments
between-stratum variance is 0: the 28 strata scatter no more than binomial noise about their family
means. So the shrinkage pools fully onto the family means. For example, L0.02 EY1 goes from 0.906
to 0.911, L0.04 EY1 from 0.950 to 0.908, and L0.03 EY0 from 0.917 to 0.937. If those shrunk rates
were the truth:

- P(pass) is 0 for A0, 0 for A1, 0.18 for A2, 0.52 for A3 and 0 for T.
- The selection is A3 with probability 0.33, A2 with 0.18, and rule 6' with 0.48.
- A3 fails the gated rules in 0.10 of runs and the twin in 0.43 (L0.04/EY1 0.20, L0.07/ATE 0.15,
  L0.02/EY0 0.12).

**Caveats.**

- Both forecasts read coverage that has already been viewed. Neither picks anything.
- The plug-in turns D5's small-n noise into truth. The shrinkage instead moves each stratum to its
  family mean but leaves its twin where it was. A stratum that D5 saw well covered (L0.04 EY1) is
  pulled down against an unmoved twin, which manufactures twin rejections. The shrunk forecast is
  therefore pessimistic on the twin rule in the opposite direction.
- Read together, the two put rule 6' at roughly 0.1-0.5, and when an arm is selected it is almost
  always A2 or A3. A forecast of rule 6' remains a plausible outcome, not a defect of the design.

## Cost

- 188000 fits.
- Budget: 11.5 CPU-h at 0.22 s a fit. The re-run smoke ([smoke.md](smoke.md)) measured 0.12-0.21 s, mean
  0.15, which gives about 8 CPU-h.
- 4 shards of 188 units and 47000 replicates, 2.87 CPU-h each at the budget rate. That is about
  45-60 min of wall time per shard on 4 cores, plus setup.

## Questions for the design review

1. **Interval-shape confound.** Clustered fits use identity-scale t intervals, while the `_noid`
   twins use mover / range-logit intervals. The per-law twin difference therefore mixes the count
   effect with the interval shape.
   The review (E) finds the logit interval narrower at these truths, so shape cannot explain the
   twin covering better, and the margin absorbs the rest.
2. **Strictness at large n.** Addressed by the review's A and C. The gate now reads only the
   stratum, and the twin rule has the margin delta.
3. **Residual shortfall outside the stratum.** It is D5's accepted residual, re-read at higher
   power (review A). It is now report-only, guarded against new rejections, and filed under 4'.
4. **Ungated twins.** The `_noid` cells are not gated. They feed rule 3 only. The review finds this
   correct.
5. **Control share redefined.** Rule 4 is now an incremental share among A0-supported fits, not
   D5's absolute share. The review finds this correct.
6. **Documentation not updated.** The library's `docs/technical-reference/inference.md` does not
   yet describe the three constants. That waits for the selection.
7. **A1 and the viewed reading.** A1 is the quantile-free version of the df-at-c_fac reading that
   D5 viewed, and it is weaker (x1.0165 against x1.0222 at c_fac = 17). It is expected to fail.

## After the run

Run `python d6_select.py select` on the complete key. If an arm is selected, set its constants on
the tmle branch, remove the TODOs and document them in `inference.md`. Under rule 6', file the
readings and keep the blocker.
