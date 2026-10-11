import sys, warnings
sys.path[:0]=["C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x27"]
import numpy as np
import tests.e2e.test_ltmle_msm as e
import tests.unit.test_cross_fitted_longitudinal_msm as u
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
frame,_=e.make_longitudinal(n=1500, seed=1)
def gap(plain, model):
    out=0.0; ic=0.0
    for m in model.msm_fits:
        for c, cell in enumerate(m.model.cells):
            r=u._plain_fit(plain, cell.label, cell.horizon, m.cause)
            out=max(out, abs(m.beta[c]/r.psi_scaled-1)); ic=max(ic, np.max(np.abs(m.influence_curves[:,c]-r.influence_curve_scaled)))
    return out, ic
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    for k in (1,5):
        for link in ("identity","logit"):
            labels=("always","never","early") if link=="identity" else ("always","never")
            spec={l:e.SPEC[l] for l in labels}
            s={**e.FAST,"n_folds":k,"tol":1e-11}
            plain=LTMLE(spec, reference="never", **s).fit(frame, **e.COLUMNS)
            d=e.saturated(labels)
            msm=d if link=="identity" else MSM(design=d.design, terms=labels, link="logit", design_kind="known")
            model=LTMLE(spec, msm=msm, **s).fit(frame, **e.COLUMNS)
            b=model.msm_fits[0].beta; 
            if link=="logit":
                rel=max(abs(1/(1+np.exp(-model[f"msm_regimen[{l}]"].psi))/plain[f"ey_regimen[{l}]"].psi-1) for l in labels); print("e2e",k,link,rel, model.msm_fits[0].converged, plain.converged)
            else:
                print("e2e",k,link,gap(plain,model), model.msm_fits[0].converged, plain.converged)
    for name,f in u.PAIRS.items():
        u.REDUCTION_TOL=1e-11
        p,m=f(); print("unit",name,gap(p,m), all(x.converged for x in m.msm_fits), p.converged)
    print("warnings",[str(x.message)[:80] for x in w if "converge" in str(x.message) or "drive" in str(x.message)])
