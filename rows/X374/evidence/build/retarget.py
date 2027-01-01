from tests.unit import test_projection_basis as t
from cleverly.estimators.serialize import dumps, loads
for scale in ["identity","difference","log_ratio","dose"]:
    data,cols,extra=t.varied("missing")
    if scale=="dose":
        data,cols,extra=t.dosed(),t.CONTINUOUS,t.dose_axis()
    else:
        extra.update(t.axis(scale))
    r=loads(dumps(t.fit(data,columns=cols,step_bound=.05,iterate="best",stopping="scaled_var",**extra)))
    estimates,fl=r.estimator.retarget(r.data,r.repeats[0].nuisance,estimands=r.config.estimands,conditions=r.config.support_conditions)
    for k,e in r.estimates.items():
        a=estimates[k]
        print(scale,k,e.psi-a.psi,e.plugin_std_error-a.plugin_std_error,e.inference,a.inference,e.support.label,a.support.label)
