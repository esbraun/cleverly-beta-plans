"""Independent report and split accounting, with a known randomized truth."""
import numpy as np
from scipy.special import expit
from scipy.integrate import quad
from scipy.stats import norm
from tests.unit.test_few_folds import _fit, TMLE, MethodConfigurationError
from view import view

truth = quad(lambda z: norm.pdf(z)*sum(
    expit(.4*(2**.5*z+a)+.3)-expit(.4*(2**.5*z+a)) for a in (0,1))/2,
    -10,10)[0]
print("true ATE", truth)
for k in (2,5):
    fit = _fit(TMLE, n_folds=k, repeats=3)
    raw = [r.estimates["ate"] for r in fit.repeats]
    public = [view(r)["ate"] for r in fit.repeats]
    x = np.array([p.psi for p in public])
    assert all(p.psi==e.psi and p.plugin_spread==e.plugin_std_error for p,e in zip(public,raw))
    assert all(not any(hasattr(p,a) for a in ("ci","support","pvalue","plugin_interval","wald_test")) for p in public)
    m = np.median(x)
    v = np.median([e.variance+(e.psi-m)**2 for e in raw])
    print(k, m,v,fit["ate"].variance, fit.repeat_spread(), np.std(x,ddof=1))
    assert m==fit["ate"].psi
    assert np.isclose(fit.repeat_spread()["ate"],np.std(x,ddof=1),atol=1e-14)
    try:
        solo,_ = fit.estimator.retarget(fit.data, fit.nuisance, estimands=["ate"])
    except MethodConfigurationError as exc:
        assert k==2 and "one split" in str(exc)
        print("solo refused")
    else:
        e = solo["ate"]
        print("retarget",e.psi,e.ci,e.support.row,raw[0].support.row)
        assert k==5 and e.psi==x[0]
