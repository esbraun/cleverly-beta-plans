# P1 plan review 3 (rev 2.1)

**Verdict: implement.** Rev 2.1 introduces no new blockers and no new majors.

Scope: only new blockers and majors that rev 2.1 introduced. The checks named in the request are
below, together with three minor observations. Every number comes from the committed probe logs
in `_p1_probes/`.

## Verified

- **N1, CATE scale (5.2).** `n1_cate.log` line 2 (moderate, n=4000, k=5): EP main terms has mean
  0.730 (SD 0.386) and the T-learner on main terms has 3.153 (SD 0.395). Line 6: EP passes the
  `log 3` rescue gate with P=1.000 and the growth gate with P=0.967. The T-learner fails both gates
  with P=1.000, so the control fails as required.
- **N1, CRR scale (5.3).** `n1_crr.log` line 4 (limited, n=4000): EP with the intercept learner
  (`arm_mean`) has mean -0.074 (SD 0.126) and the T-learner has 1.053 (SD 0.448). Line 10: the
  T-learner fails the `log 1.5` gate with P=1.000, and EP passes it with P=1.000. Plan lines
  1197-1200 set the margin at `log 1.5`, which matches these numbers.
- **N2.** R is set from the pilot SD with a declared power target. The rule is mechanical and
  leaves no free choice after the pilot.
- **theta_n0.** It is the oracle DR-learner, the ERM of the one-step risk with the true
  nuisances, as stated in P1-sources.md addendum A1. Plan lines 1192-1195 define it the same way.
  The Thm 5 rate terms are little-o, and the plan no longer claims an O_p rate.
- **d=20 law.** It matches hte3 `sim.CATEHighDim` as read in A2. W = rtmvnorm/2, so W lies in
  [-1, 1]. The divisor is /5 under positivity and /1.3 without it. The baseline adds the
  sin(5W) term. The noise is truncated at ±4, a difference of about 6e-5 in variance that the plan
  declares.
- **m1 to m7.** Each finding is fixed as the change log maps it. The m5 control has ratio 0.78 and
  fails with P=1.000.
- **hapc.** Removed everywhere except the change log (lines 13-14, 28) and the scope note
  (lines 320-322). No study changes (line 1308). `uv_numpy.log` agrees with the withdrawn N4
  analysis.

## Minor observations (not gating)

1. **CRR Thm 5 gate is weak on the ensemble cells.** On those cells the misspecified main-terms
   T-learner beats the oracle (`n1_crr.log` line 4: mean -0.872 at n=4000, limited). So the
   `log 1.5` oracle gate says little about debiasing there. The intercept-learner rescue cell
   covers the claim, so this is not a major. A sentence in 5.3 saying so would help readers.
2. **No declared action for a non-PD Hessian.** Plan line 1194 checks and records a
   positive-definite Hessian for the oracle Newton solve, but it does not say what happens if a
   replicate fails the check (drop the replicate, count it as a failure, or restart). Declare
   this before the run.
3. **Margins under a law change.** If the hte3 d=3 or CRR law turns out to differ from the
   plan's reading, only R is recomputed. Say explicitly that the margins stay fixed in that case.

Budget: about 235 CPU-hours (up to 340), and every run finishes in under 24 hours. Both are
unchanged in substance from rev 2.
