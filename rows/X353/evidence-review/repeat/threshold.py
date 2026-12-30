from base import *
exec(source("routes").split("for kind in")[0])
import cleverly.inference.unseen_history as uh
real=uh.UnseenShift.withholds
for q in [.011,.012,.013,.014,.015,.016,.017,.018]:
    a.update(q1=q,q0=q)
    for kind in ("ship","new"):
        uh.UnseenShift.withholds=real
        r=run(kind,edit=censor,**a)
        e=r.estimates["risk_regimen[stay @ t=2]"]
        print(q,kind,e.inference,round(e.plugin_std_error,7),e.support.label)
        if kind=="ship": old=e
    if not old.supplies_inference and e.supplies_inference:
        orig=P.est.with_unseen
        def keep(est,sh,var,support):
            if est.name==e.name: var=old.variance
            return orig(est,sh,var,support)
        P.est.with_unseen=keep
        print("old denominator",run("new",edit=censor,**a).estimates[e.name].inference)
        break
