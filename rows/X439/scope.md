# X439: the parametric g-formula fails on a regimen that mixes a policy with an odds tilt

Found on 2027-01-02 while X413 was joined. It is on cleverly-tmle main too.

**What happens.** `ParametricGFormula` raises a bare `ValueError` for a regimen whose rule is a policy (`HALF`) at one time and `Incremental(2.0)` at the other, in either order. It asks for the numerator before the tilt is attached. The [script](evidence/policy.py) runs on a checkout that has `tests/unit/test_unseen_history_share.py`.

**Severity.** S3: a well-posed request stops with an unclear error. No wrong number is shown.

**The work.** Attach the tilt before the numerator is read, so that the fit runs. Check the value against a g-computation worked out by hand for both orders, and against `LTMLE` on the same regimen. Say which other estimators take such a regimen, and give a clear refusal where one can't. Regimens without a tilt stay bit for bit.
