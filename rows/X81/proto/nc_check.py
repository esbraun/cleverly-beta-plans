import sys, warnings; warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import canonical_adaptive_iptw as s
f = s.draw_frame("cn", 2000, 5)
for est in (["ey_obs"], ["ey_obs","par"]):
    r = (s._estimator(s.DEGREE["cn"], treatment=s.laws.CellFrequency(), missingness=s.laws.CellFrequency(), seed=5, estimands=est)
         .fit(f, outcome="Y", treatment="A", covariates=["W"], delta="Delta").single())
    print(est, "fits_treatment=", r.nuisance.fits_treatment, "estimates=", list(r.estimates))
