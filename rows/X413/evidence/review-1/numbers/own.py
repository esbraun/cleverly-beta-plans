import sim, numpy as np, pandas as pd
from reach import scan
from cleverly.estimators import TMLE
def point(n,s,p,b,delta,N):
    o=[]
    for i in range(N):
        r=np.random.default_rng([9413,i])
        x=r.binomial(1,s,n)
        g=np.where(x,p,.5)
        a=r.binomial(1,g)
        y=r.binomial(1,b+delta*a*x)
        d=pd.DataFrame(dict(x=x,a=a,y=y))
        f=TMLE(cross_fit=False,estimands=('ey1','ey0','ate'),outcome_learner=sim.LR(),
            treatment_learner=sim.LR(),g_bounds=(.005,.995),random_state=1).fit(
            d,outcome='y',treatment='a',covariates=['x'],treatment_probabilities=g).single()
        z=[]
        for j in [1,0]:
            h=g if j else 1-g
            q=np.asarray(f.nuisance.outcome.arms[float(j)])
            z.append(scan(1/h,h,np.ones(n),q,np.asarray(f['ey'+str(j)].influence_curve),1)[0])
        for key,t,v in [('ey1',b+delta*s,z[0]),('ate',delta*s,max(z))]:
            e=f[key]
            l,u=e.plugin_interval
            o.append([key,l<=t<=u,v,e.support.label=='supported'])
    for k,t in pd.DataFrame(o,columns=['key','hit','v','old']).groupby('key'):
        print(k,n,s,p,b,delta,len(t),t.hit.sum(),t.old.sum(),*((len(u),int(u.hit.sum())) for u in [t[t.v<=1],t[t.v<=.8]]),flush=True)
for law in [(3000,.01,.01,.1,.75),(1000,.15,.1,.25,.6),(6000,.045,.02,.25,.7),(2000,.08,.04,.25,.7),(4000,.06,.03,.4,.55)]:
    point(*law,80)
