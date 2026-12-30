"""Same fit safeguards, wrong Q versus table truth."""
from unit import base, trial, np
from tests.unit import test_score_assessment_tmle as t
import warnings

warnings.simplefilter("ignore")
def stats(a,u):
    e = a["calibration[S]"]
    return np.array([a.span["rank"], a["calibration[(intercept)]"].psi, e.psi*u,
                     e.std_error*u, *np.multiply(e.ci, u), e.score*u, a["risk_difference"].psi])

if __name__ == "__main__":
    fit,data,d = t.six()
    s = d.S.to_numpy()
    old = t.SIX_QI
    try:
        t.SIX_QI = t.SIX_Q
        oracle,_ = t.six_fit(d)
    finally:
        t.SIX_QI = old
    for scale in ["difference","log_ratio"]:
        print(scale,t.six_truth(t.SIX_Q, scale, (t.S6,)))
        for u in [1.,1e-12,1e12]:
            for fn,f,label in [(base,fit,"base"),(trial,fit,"unit"),(trial,oracle,"truth")]:
                try:
                    a=fn(f,data,{"S":s*u},scale=scale)
                    print(u,label,stats(a,u),a.status)
                except Exception as err:
                    print(u,label,type(err).__name__,str(err)[:110])
