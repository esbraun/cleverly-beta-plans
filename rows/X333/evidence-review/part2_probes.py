"""The review's probes. usage: PYTHONPATH=<src>:<tests/unit> python probes.py"""
import warnings
from test_projection_fold_rank import *
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear, Modifiers
from sklearn.dummy import DummyRegressor
i = FOLDS[0]; z = np.random.default_rng(3).normal(size=N)
def both(link):
    return {"effect_modification": EffectModification(Linear(["V","U"]), Modifiers(["V","U"]), link)}
def fl(r): return next(iter(r.fluctuations.values()))
def narrow(link, delta, shift, tol=1e-10, rare=True, **kw):
    d = frame(np.concatenate([t[:30] for t in (FOLDS[1:] if rare else FOLDS)])).assign(U=z+shift)
    d.loc[i,"U"] = shift+delta*z[i]; d.loc[i,"Y"] += 2*z[i]*d.A[i]
    try: r = fit(d, targeting_scheme="fold", outcome_learner=DummyRegressor(), tol=tol, **both(link), **kw).single()
    except Exception as e: print(f"{link} d={delta} s={shift} rare={rare} {kw}: {type(e).__name__} {str(e)[:70]}"); return
    f=fl(r); e=list(r.estimates.values())[-1]; a=d.A.values[i]; p=r.nuisance.propensity.arm(1.)[i]
    g=np.where(a,p,1-p); s=(z[i]*(2*a-1)*(d.Y.values[i]/20-f.targeted.observed[i])/g).mean()
    print(f"{link} d={delta} s={shift} tol={tol} rare={rare} {kw}: psi={e.psi:.10f} se={e.plugin_std_error:.8f} conv={f.converged} zscore={s:.2e} status={e.inference_status if hasattr(e,'inference_status') else ''}")
if __name__=="__main__":
    for s in (0,1):
        narrow("difference",1e-6,s,1e-7); narrow("difference",1e-9,s)
        narrow("difference",1e-6,s); narrow("difference",1e-6,s,fluctuation="linear")
        narrow("difference",1e-6,s,stopping="sample_size"); narrow("difference",1e-6,s,targeting="one_step")
        for dl in (1e-3,1e-4,1e-5): narrow("log_ratio",dl,s)
        narrow("log_ratio",1e-5,s,rare=False); narrow("difference",1e-6,s,rare=False); narrow("difference",1e-9,s,rare=False)
    d = frame(np.arange(150)).assign(wt=1.)
    d.loc[i,"V"]=d.loc[i,"A"]; d.loc[i[0],"V"]=1-d.A[i[0]]
    for w0 in (1e-20,1e-12,1e-6):
        d.loc[i[0],"wt"]=w0
        for s in (0,1):
            for kind in ("linear","logistic"):
                try: r=fit(d.assign(V=d.V+s),**msm(additive=True),targeting_scheme="fold",outcome_learner=DummyRegressor(),columns={"weights":"wt"},fluctuation=kind).single()
                except Exception as e: print("w",w0,s,kind,type(e).__name__,str(e)[:90]); continue
                print("w",w0,s,kind,bool(r.cv_targeting.fold_evaluated),fl(r).folds[0].converged,[round(float(e.psi),6) for e in r.estimates.values()])
