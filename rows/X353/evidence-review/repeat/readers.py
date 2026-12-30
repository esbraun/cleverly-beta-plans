from base import *
from cleverly.inference.bootstrap import BootstrapResult
from cleverly.inference.results import attach_bootstrap
from cleverly.estimators.serialize import loads,dumps
exec(source("routes").split("for kind in")[0])
a.update(q1=.005,q0=.005)
x="risk_regimen[stay @ t=2]"
y=x.replace("stay","never").replace("t=2","t=1")
for kind in ("ship","new"):
    r=run(kind,edit=censor,**a)
    dr={n:np.random.default_rng(123).normal(e.psi,.01,200) for n,e in r.estimates.items()}
    t=attach_bootstrap(r,BootstrapResult(dr,200,0,"rows"))
    for rr in [t,loads(dumps(t))]:
        c=rr.contrast(lambda v:v[0]-v[1],[x,y])
        print(kind,rr.estimates[x].bootstrap.diagnostic,c.inference,c.plugin_std_error,band_member(c))
        for names in [[x],[next(k for k in rr.estimates if 't=2' in k and not k.startswith('risk_regimen'))]]:
            try: print(names,rr.covariance(names).shape)
            except Exception as err: print(str(err)[:98])
exec(pathlib.Path("scratch/zero.py").read_text().replace("else .05","else 0.").replace('["original","one","zero","empty"]','["one","zero","empty"]'))
