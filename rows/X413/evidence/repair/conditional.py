"""Redo the review comparison with the targeted prediction and actual residual column."""
import check
from more import *
from sklearn.linear_model import LinearRegression
import importlib
module=importlib.import_module('cleverly.estimators.tmle')
original=module._point_findings
def capture(estimates,ctx,nuisance,records,group,*args):
    out=original(estimates,ctx,nuisance,records,group,*args)
    if group not in ("att","atc"): return out
    cond=int(group=="att")
    own=ctx.treatment==cond
    g=nuisance.propensity.values
    h=g[:,cond]/own.mean()
    for arm in (0,1):
        c=h/np.clip(g[:,arm],.05,.95)
        q=ctx.scaler.unscale_levels(ctx.targeted.arms[arm])
        y=ctx.scaler.unscale_levels(ctx.scaled)
        residual=np.where(ctx.treatment==arm,y-q,0.)
        col=ctx.submodel.contrast_column_for(1.)*(1 if arm else -1)
        curve=col*residual+own/own.mean()*(q-q[own].mean())
        print(group,arm,'half',round(half(c,g[:,arm]),3),'shift',round(unit(c,g[:,arm],h,2*y.std(),np.linalg.norm(curve)),3))
    return out
r=np.random.default_rng(2);dy=d.assign(Y=d.Y*3+r.normal(size=len(d)))
with patch.object(module,'_point_findings',capture):
    f,b,l=cap(lambda:TMLE(cross_fit=False,estimands=("att","atc"),**{**opt,"outcome_learner":LinearRegression()}).fit(dy,**kw).single())
print('observed',b)
