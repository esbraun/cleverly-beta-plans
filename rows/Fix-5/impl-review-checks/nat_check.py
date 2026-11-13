import warnings, numpy as np
from tests.unit import test_policy_variance as T
from tests.studies import mtp_pricing_common as common
from tests.studies import canonical_mtp_pricing as pricing
from cleverly.longitudinal import LTMLE
for a, c in ((3.0, 2.0), (7.3, -1.1), (0.37, 0.2)):
    frame = common.sample(1500, 11, 2)
    frame = frame.assign(Y=a * frame["Y"] + c)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = LTMLE(common.regimens(pricing.LABELS, 2), **T._settings(variance="policy_weighted", q_bounds=(c, a+c))).fit(frame, outcome="Y", **pricing.roles(2))
    p = r[T.NATURAL].policy
    print(a, c, r[T.NATURAL].variance_source, p.policy_variance - p.influence_variance)
