from base import *
from cleverly.inference.multiplier import simultaneous_bands
from cleverly.estimators.serialize import dumps,loads
exec(source("routes").split("for kind in")[0])
x="risk_regimen[stay @ t=2]"
y=x.replace("stay","never")
def check(r):
    e=r.estimates[x]
    def test(f):
        try: return f()
        except Exception as er: return type(er).__name__+" "+str(er)[:42]
    c=r.contrast(lambda v:v[0]-v[1],[x,y])
    def band(names):
        return simultaneous_bands({n:r.estimates[n] for n in names},random_state=1).critical_value
    print(e.inference,e.support.label,round(e.plugin_std_error,6),e.node is not None,sum(map(band_member,r.estimates.values())),c.inference,test(lambda:round(c.std_error,6)),test(lambda:r.covariance().shape),test(lambda:r.covariance([y]).shape),test(lambda:band([x,y])),test(lambda:band([y])))
for q in [.2,.005,.01,.02,.025,.03,.04,.05]:
    a.update(q1=q,q0=q)
    for kind in ("ship","new"):
        print(q,kind,end=" ")
        r=run(kind,edit=censor,**a)
        check(r)
        if q in (.2,.005):
            try: check(loads(dumps(r)))
            except Exception as er: print(type(er).__name__,str(er)[:120])

