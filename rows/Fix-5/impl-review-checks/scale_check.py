import warnings, numpy as np
from tests.unit import test_policy_variance as T
from tests.studies import mtp_pricing_common as common
from tests.studies import canonical_mtp_pricing as pricing
from cleverly.longitudinal import LTMLE, SDR
for est in (LTMLE, SDR):
    out = []
    for a, c in ((1.0, 0.0), (3.0, 2.0)):
        frame = common.sample(1500, 11, 2)
        frame = frame.assign(Y=a * frame["Y"] + c)
        kw = dict(q_bounds=(c, a + c)) if a != 1.0 else {}
        if a != 1.0:
            pass
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                r = est(common.regimens(pricing.LABELS, 2), **T._settings(variance="policy_weighted", **kw)).fit(frame, outcome="Y", **pricing.roles(2))
            except TypeError as e:
                print("TypeError", e); r = est(common.regimens(pricing.LABELS, 2), **T._settings(variance="policy_weighted", **kw)).fit(frame, outcome="Y", **pricing.roles(2))
        m = r[T.DOWN].policy.covariance.matrix
        out.append((m, r[T.DOWN].policy.influence_variance, r.scaler.range if hasattr(r,'scaler') else None))
    print(est.__name__, "pw ratio", out[1][0] / out[0][0], "ic ratio", out[1][1] / out[0][1], out[0][2], out[1][2])
