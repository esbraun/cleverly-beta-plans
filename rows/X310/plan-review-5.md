# Plan review 5 of rev 5 (plans commit 06adb40f)

Narrow repeat review. Scope: the remediation of plan review 4 (`rows/X310/plan-review-4.md`, its
table "Remediation (plan rev 5)") and what those fixes touched, read from
`git diff c1cde5f7 06adb40f -- rows/X310/plan.md`. Code claims checked against cleverly-tmle
`fbfcb136`. Unchanged work is not re-reviewed. Section 5.2 is judged on definitions and soundness
only, since rev 6 sets its R and CPU-hours.

## Status of review 4 findings

| finding | status | note |
| --- | --- | --- |
| M1 | fixed, with m1 and m2 below | "No defect" now requires G1 on the k2 and k5 cells; the G1-fails state goes to the n-defect branch, whose text still describes only a k10 failure |
| M2 | fixed, with m4 below | Newcombe method 10 is unconditional. A simulation below puts its level at the margin under 0.01 |
| m1 | fixed | `src/cleverly/estimators/tmle.py:5828` returns `median_estimates(per_repeat)`; `:5829-5832` is the learned-rule `mean_over_splits`; `:9252-9253` states the aggregate; `REPEATS` odd clause at `_support.py:1108-1109`; point key `"repeated"` at `:2196-2198` |
| m2 | fixed | controls fit k10 s0 and s1 on their own draws and inject at `r_10_c + delta` |
| m3 | fixed | design-bug branch, off-rate arm named in limits, undetermined noted, r11 gates listed |
| m4 | fixed | weighted errors for `TMLE`, the sequential estimators and `IPSI` |
| m5 | fixed | tolerance 0.005, rr reported only on a miss; see m3 below for its interaction with the blow-up fallback |
| m6 | fixed, with m3 below | baseline pooled over k10 s0 and s1 (both are fitted per draw, "Fits per draw"); fallback declared |
| m7 | fixed | one record per draw x fit x estimand; k2 and k5 SE ratios beside k10 |

## Blockers

None.

## Majors

None.

## Minors

**m1. The n-defect branch text does not cover the state M1's fix sends to it.**
Evidence. Section 1, the n-defect state is now "every K gate passes, and G0, or G1 on the k2 or k5
cells, fails". The branch text below it still reads "G1 on k2 is read relative to k10. The k10
failure is diagnosed in this row ...". When G0 passes and G1 fails on k2 (review 4 M1's example:
k10 SE ratio 0.955, k2 about 0.92, G1-relative 0.965), there is no k10 failure to diagnose. The
red cell is the k2 cell. "Read relative to k10" is G1-relative, which has already passed.
Fix. In the branch, say that the cell to diagnose is whichever failed G1: k10 (G0), k2 or k5. A
defect is fixed within the row. A finite-sample red with no defect follows the `guide/studies.md`
red-cell rule for that cell, with an owner in the Red-cell owners table.

**m2. The G1 bullet in 5.2 still says "Reported in every branch".**
Evidence. Section 1 now makes G1 on the k2 and k5 cells a condition of "No defect". The bullet in
5.2 was not updated (review 4 M1 asked for this). The sizing ("SE ratios of 1 ... every gate of the
family") must count G1 on k2 and k5 among the gates it sizes for.
Fix. "Gates the No-defect outcome on the k2 and k5 cells (section 1); reported in every other
branch." Name G1 on k2 and k5 in the sizing's family.

**m3. The blow-up fallback hands the tail to the wrong gate.**
Evidence. 5.2: "the clause becomes a reported reading and the robust twin carries the tail". rr_K
is a within-draw median of pairwise differences, averaged by a 10% trimmed mean (5.1). It is built
to be insensitive to rare large deviations, so it cannot carry a tail. The non-robust G-r does. A
blow-up excess p at 5 SE adds at least 25p to r_2, which is 0.125 at the 0.005 margin, well over
G-r's 0.04. Two more points:
- Under m5's fix, rr can already be "reported only". The two fallbacks can then both apply.
- The blow-up can-fail control (1% at 8 SE) is stated only against the clause.

Fix. Say that G-r carries the tail when the clause is reported. Require the blow-up can-fail
control to fail G-r as well, with power at least 0.90 at the declared R. G-r keeps gating
whichever fallbacks apply.

**m4. Say whether the Newcombe bound is one-sided 99% or the upper end of a two-sided 99%
interval, and record the level check.**
Evidence. A simulation of Newcombe method 10 (Wilson marginals, plain phi; 40,000 replicates,
seed 1, `.venv` numpy) estimated P(pass) at a true difference of exactly 0.005. The R and
(pi_a, pi_b, pi_c) grid included review 4's worst cells (R = 5,000, `pi_b = 0.0055`,
`pi_c = 0.0005`; R = 3,000, `pi_b = 0.005`, `pi_c = 0`).
- One-sided 99% (z = 2.326): 0.0046 to 0.0089. This is within the 0.01 level.
- Two-sided (z = 2.576): 0.0019 to 0.0040. This is conservative and costs R against the 1.5x
  fallback threshold.

The 1.5x threshold also needs the power the clause's R is sized for. The sizing already gives this
implicitly, as a zero difference at the pilot's upper baseline inside the family's 0.95.
Fix. Declare a one-sided 99% bound (z = 2.326 in the Wilson limits) and method 10 without
continuity correction. State that "the R this clause needs" is the R at which its pass probability
in the family simulation stays at the sizing target. If the design test's level check exceeds 0.01
in any grid cell, fall back to an exact unconditional bound.

## 5.1 buildability

Rev 5 changes three things on the pilot side: the record schema, k2 and k5 SE ratios, and the k10
baseline pooled over s0 and s1. All three use fits the pilot already makes ("Fits per draw": k10
s0 and s1, k5 s0 and s1, k2 s0 to s4). They can be built at `fbfcb136`. "Nuisance RMSE ingredients
per node" should include what the weighted B of section 5 needs: per-node (G_hat - G) / G_hat
and, for `IPSI`, the tilted-ratio error at 250 and 450 training rows. Otherwise rev 6 cannot
recompute B from the records. This is a wording check for the driver, not a finding. None of
m1 to m4 changes what the pilot fits.

## Verdict

implement

## Remediation

All four minors adopted in the same revision (rev 5, folded before merge): m1 n-defect text, m2 G1 bullet, m3 G-r carries the tail and the blow-up can-fail control must fail it, m4 one-sided bound with no continuity correction, defined R, exact unconditional fallback. No further review (minors only).
