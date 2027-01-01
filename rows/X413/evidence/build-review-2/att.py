"""ATT and ATC of a continuous outcome against the plan's script: h = chance of the conditioning arm over its share"""
from more import *
from sklearn.linear_model import LinearRegression
r=np.random.default_rng(2); dy=d.assign(Y=d.Y*3+r.normal(size=len(d)))
f,b,l=cap(lambda:TMLE(cross_fit=False,estimands=("att","atc"),**{**opt,"outcome_learner":LinearRegression()}).fit(dy,**kw).single())
g=np.asarray(f.nuisance.propensity.values); A=dy.A.values
for cond in(1,0):
    for a in(0,1):
        h=g[:,cond]/(A==cond).mean(); c=h/np.clip(g[:,a],.05,.95); m,t=unit(c,g[:,a],h,1.,1.),b[f"arm {a} among arm {cond}"]; print(cond,a,"half",round(half(c,g[:,a]),3),t[0],"share",round(m/len(A),5),"shift x se / range",t[1])
        q=np.asarray(f.nuisance.outcome.arms[float(a)]); Q=q if q.max()>1.5 or q.min()<-.5 else None; psi=(h*q).sum()/h.sum(); y=dy.Y.values; 
        D=(A==a)*c*(y-(q if Q is not None else q*(y.max()-y.min())+y.min()))+((A==cond)/(A==cond).mean())*((q-psi) if Q is not None else (q-psi)*(y.max()-y.min())); print("   script shift",round(m*2*y.std()/np.sqrt((D**2).sum()),3))
