import warnings; warnings.filterwarnings("ignore")
import proto2 as proto, numpy as np, sys
from cleverly.longitudinal import sequential as S
class Stop(BaseException): pass
_p=S.preflight_policy_support
def stop(d,p,h,f): _p(d,p,h,f); raise Stop
S.preflight_policy_support=stop
def run(tag,draw,fit,mode,n,k):
    v=[]; bad=0
    for s in range(k):
        proto.LOG.clear(); proto.MODE=mode; d=draw(n,s)
        try: fit(d); bad+=1
        except Stop: pass
        except Exception as e: bad+=1; last=repr(e)[:200]
        if proto.LOG: v.append(max(x[1]*np.sqrt(x[2]) for x in proto.LOG))
    v=np.array(v or [np.nan]); print(f"{tag:45s} n={n} draws={len(v)} bad={bad} any unseen={np.mean(v>0):.3f} max U√n={v.max():.2f} >=.25 {np.mean(v>=.25):.3f} >=.5 {np.mean(v>=.5):.3f}",(last if bad and 'last' in dir() else ''),flush=True)
K=int(sys.argv[1])
def go(f):
    try: f()
    except Exception as e: print("ERR",repr(e)[:300],flush=True)
def a():
    from tests.studies import canonical_hazard_multinode as c, hazard_multinode_properties as p
    for lb in c.FITS: run("hazard_multinode "+lb,lambda n,s:p.draw(lb,n,s),lambda d:c.fit(lb,d),"hazard",2000,K)
def b():
    from tests.studies import canonical_hazard_time_varying_multinode as c, hazard_time_varying_multinode_law as l
    lb=next(iter(c.FITS)); run("hazard_time_varying_multinode "+lb,l.LAW.draw,lambda d:c.fit(lb,d),"hazard",2000,K)
def g():
    from tests.studies import canonical_stochastic_categorical_ltmle as c, canonical_stochastic_regimes as r, stochastic_regime_properties as p, band_t_reference_stochastic as t
    sc=list(c.STUDY.scenarios)[0] if hasattr(c.STUDY,"scenarios") else c.SCENARIO
    run("stochastic_categorical",lambda n,s:c.draw_from_seed(sc,n,s)[0],c.fit_cleverly,"iter",1000,K)
    run("band_t_reference_stochastic",lambda n,s:t.draw_from_seed(t.SCENARIO,n,s)[0],t.engine.shape(t.STOCHASTIC_CELL.source).fit,"iter",t.PRIMARY_N,K)
def e():
    from tests.studies import stochastic_categorical_ltmle_properties as p, canonical_stochastic_categorical_ltmle as c
    run("stochastic_categorical survival",p.survival_sample,p.survival_fit,"iter",1000,K)
    from tests.studies import longitudinal_mtp_common as m, longitudinal_mtp_properties as q
    run("longitudinal_mtp survival",q.survival_sample,q.survival_fit,"iter",1000,K)
go(dict(a=a,b=b,g=g,e=e)[sys.argv[2]])
