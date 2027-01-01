from common import *
import numpy as np
a=go('plain'); 
W={f"risk_regimen[{p} @ t={t}]":(1 if p=="never" else -1) for p in ("never","always") for t in (1,2)}
for d in (7,365.25):
    f=lambda c:a._linear({k:c*v for k,v in W.items()},name="x",scale="difference",support_kind="restricted_mean_difference",own_target=True)
    cmp('two visits',f(1),f(d),d)
for lab,w in (('uneven',(1,3)),):
    g=lambda c:a._linear({k:c*v*w[int(k[-2])-1] for k,v in W.items()},name="x",scale="difference",support_kind="restricted_mean_difference",own_target=True)
    cmp(lab,g(1),g(7),7)
n=["risk_regimen[always @ t=1]","risk_regimen[never @ t=1]"]
for d in (1,100):
    x=a.contrast(lambda p:d*(p[0]-p[1]),n); print('callback',d,x.interval_scale,np.array(x.plugin_interval)/d)

go('repeats',repeats=3)
D=a.data
go('zero weights',data=replace(D,weights=np.where(np.arange(D.n)%5,1.25,0.)))
go('20 clusters',data=replace(D,cluster=np.arange(D.n)%20))
from cleverly.longitudinal import DynamicRegimen
go('shared',P={"late":(0,1),"always":(1,1)})
go('shared first',P={"early":(1,0),"always":(1,1)})
go('onefold',n_folds=1)
go('bound',g_bounds=(.2,.8))
go('n40',n=40)
f=make_longitudinal_survival(n=140,seed=40491988)[0].copy()
for c in COLS["outcome"]: f[c]=0.
go('constant',raw=(f.fillna(0.),COLS|dict(censoring=None)))
go('bootstrap',n_bootstrap=20)
go('wide units',ds=(3.2e16,3.2e-17,1e9))
for cut,n in ((0,140),(0,1000),(.6,140)):
    rule=lambda h:(np.asarray(h["W1"])>cut).astype(int)
    go(f'shared rule {cut} {n}',P={"rule":DynamicRegimen("rule",(rule,rule),rule_kind="known"),"never":(0,0)},n=n,ds=(7,))
