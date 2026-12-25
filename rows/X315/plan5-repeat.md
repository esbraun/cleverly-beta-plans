# X315 repeat of the moderate-bias remediation

Independent review at 59903c6dd839 compared with dec0ec740595.
Amend then implement subject to outside clearance. No blockers or
majors, one minor and one nit. No change to the hold.

Checked projection, balance, odds constraints, three-level solution,
the 72/108 crossing and protected moderate-bias example. Laws 25 and
26 address the earlier major. Their conditional variance and coverage
derivations hold under the stated restrictions. Actual endpoint
calibration and joint power are unverified. No runs or probes.

| Finding | Owner response in rev 6 |
|---|---|
| Minor, plan.md:338–351. A forced merge could still use the new projection, failing to reproduce the old unrestricted weights. | Adopted. Use unrestricted U without projection as the isolated helper input and mutation. Keep the integrated support veto projected. |
| Nit, plan.md:269–273. Stale encoding line range. | Adopted. Pin the encoding at 19982e5de59:528–549. |

These clarify test inputs and a code citation. No change to the
method, study, thresholds or claim.
