# X151 S1 design review 2 (fixes at plans 8ce3084)

Scope: only the review-1 fixes and the cells they touch. Probe: `/tmp/claude-0/x151-s1-review/p4.py`
(20 paired replicates each of iid_giant0.9 and iid_giant0.9_insample, fitted against oracle nuisances).

## Verdict: run as is (two should-fix text edits recommended before the run; no code or gate change)

## Fixes checked

- **B1, M1 pieces formula: correct.** analyze.py:38 is the expectation of the CR1 variance for a centred
  curve with giant-row variance vg and other-row variance vo:
  E[S_g^2] = (1-s)^2 Ng vg + s^2 No vo, sum over singletons ~ No vo, true n^2 Var = Ng vg + No vo, times
  J/(J-1). At vg = vo it reduces to (1-H)J/(J-1) (0.437 at s = 0.9). The recorded pieces are internally
  consistent: smoke rep 0 of iid_giant0.9 gives sqrt(201/200 * sum_s2) / 2000 = 0.007866 = the reported se.
  `r.influence_curves["ate"]` equals `e.influence_curve` (asserted in the probe). `icvar_*` are ddof-0 variances
  about each group's own mean, which matches the formula's per-row variances. `big = Nj == Nj.max()` selects
  exactly the giant in giant designs, which are the only cells where M1 is computed (analyze.py:34). It selects
  several clusters in equal/tenlarge/fewlarge, but those values are only stored, never read. Probe, cf, R = 20:
  pieces imply SD(psi) 0.0272 against an observed 0.0281 (vg 1.53, vo 1.07). In sample: 0.0222 against 0.0197.
  Both agree within the ~16% sampling error of an SD at R = 20.
- **In-sample pairing: correct.** `"iid_giant0.9_insample".removesuffix("_insample")` gives the twin's crc32 base
  (634320094, the same for both). The smoke files agree: both cells' rep 0 used the same data, because psi differs
  only through the fit. `str.removesuffix` needs Python 3.9 or later, which the venv has. Pairing affects no gate.
  The in-sample cells are reported only, and G0 and G1 still read distinct streams.
- **S1/S2 text:** the waiver and the G0/G1 probabilities match review 1's numbers.
- **S3 cells:** tenlarge sizes sum to 2,000, J = 110, 1/H = 36.4. The new cells are reported only, and the gated
  list is unchanged (analyze.py:49). The leverage-adjusted SE is as declared.
- **Nits:** G1 errored replicates are printed (analyze.py:50).

## Should-fix (declaration text only)

**R2-S1. Leverage-adjusted SE claim is too strong for the cross-fitted giant cells.** design.md says it "is
unbiased under iid rows". That holds only when the curve's variance is the same on all rows. With vg != vo its
expectation is (1-s)Ng vg + s^2 No vo/(1-s) + No vo. At s = 0.9, vg/vo = 1.45 (probe) this gives an SE ratio
of about 0.85, not 1. A shortfall in iid_giant0.9 (and to a lesser extent 0.7) would then be read wrongly as
evidence against correcting the variance. Fix: say "unbiased under iid rows with a homoscedastic curve, which in
sample holds; in the cross-fitted giant cells expect about 0.85 at share 0.9 for the reason in B1".

**R2-S2. Declare what an M1 miss on a cross-fitted cell means.** The pieces see only per-row variance. A
fold-level nuisance error shared by all 1,800 giant rows (their nuisances come from one 180-row fit) adds to
Var(psi) without entering vg. CR1 then sees (1-s)^2 of it, like any giant-level effect. The probe shows the fitted
cf psi moving away from the oracle psi with SD 0.019 (in sample 0.003), and a mean of +0.0063 (SE 0.004). The
pieces still match at R = 20, but a small shared component could push the cf ratio just below the prediction at
R = 1,000, where the interval is ±0.025. Fix: declare M1 primary on iid_giant0.9_insample. A cf miss with an
in-sample hit is read as "mass mechanism plus a fold-level nuisance component", not as a failed mechanism.

## Nit

- `s_largest` sums every cluster of maximal size, so in equal/fewlarge/tenlarge it is not the largest cluster's sum.
  No reading uses it there; a comment would avoid misuse later.
