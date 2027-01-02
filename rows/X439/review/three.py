"""Three visits, one or two tilts beside a policy: own plug-in enumeration, LTMLE and the saved products."""
import warnings, sys
from itertools import product
import numpy as np, pandas as pd
sys.path.insert(0,'/home/user/x439')
from cleverly.interventions import Incremental, Stochastic
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE, DynamicRegimen, ParametricGFormula
warnings.simplefilter("ignore")
rng=np.random.default_rng(4)
n=4000
ex=lambda x:1/(1+np.exp(-x))
W=rng.integers(0,2,n); A=rng.binomial(1,ex(-.5+.8*W)); L=rng.binomial(1,ex(-.3+A-.5*W))
B=rng.binomial(1,ex(-.6+.9*L+.5*A)); M=rng.binomial(1,ex(-.4+.7*B+.6*L*A)); C=rng.binomial(1,ex(-.7+M+.4*B-.3*W))
Y=rng.binomial(1,ex(-1+.8*A*M+.6*B+.7*C*L-.5*W))
d=pd.DataFrame(dict(W=W,A=A,L=L,B=B,M=M,C=C,Y=Y))
def pol(h):   # depends on history: last covariate column
    x=np.asarray(h); p=np.where(x[:,0]>0,.7,.35) ; return np.column_stack([1-p,p])
P=Stochastic(pol,"hist",density_kind="known")
def cp(y,cols):
    g=d.groupby(cols)[y].mean() if cols else None
    return (lambda *k: g[k if len(k)>1 else k[0]])
pa=cp('A',['W']);pl=cp('L',['W','A']);pb=cp('B',['W','A','L']);pm=cp('M',['W','A','L','B']);pc=cp('C',['W','A','L','B','M']);my=cp('Y',['W','A','L','B','M','C'])
f=lambda p,x:p if x else 1-p
def q(rule,g,hist0):
    if isinstance(rule,Incremental): o=rule.delta; return o*g/(o*g+1-g)
    if rule is P: return .7 if hist0>0 else .35
    return float(rule)
def truth(rules):
    t=0
    for w,a,l,b,m,c in product(range(2),repeat=6):
        t+=np.mean(W==w)*f(q(rules[0],pa(w),w),a)*f(pl(w,a),l)*f(q(rules[1],pb(w,a,l),w),b)*f(pm(w,a,l,b),m)*f(q(rules[2],pc(w,a,l,b,m),w),c)*my(w,a,l,b,m,c)
    return t
T,S=Incremental(2.5),Incremental(.4)
sets={"PTT":(P,T,S),"TPT":(T,P,S),"TTP":(T,S,P),"P1T":(P,1,T),"T0P":(T,0,P),"PPT":(P,P,T)}
sat=GLM(interactions=8,tol=1e-12)
roles=dict(outcome="Y",treatment=["A","B","C"],baseline=["W"],time_varying=[[],["L"],["M"]])
plans={k:DynamicRegimen(k,v) for k,v in sets.items()}
opt=dict(random_state=1,simultaneous=False,outcome_learner=sat,treatment_learner=sat)
if __name__=="__main__":
    r=ParametricGFormula(plans,n_draws=400,covariate_learner=sat,**opt).fit(d,**roles)
    G=np.column_stack([[pa(*x) for x in d[['W']].values],[pb(*x) for x in d[['W','A','L']].values],[pc(*x) for x in d[['W','A','L','B','M']].values]])
    lt=LTMLE(plans,n_folds=1,pseudo_learner=sat,**opt).fit(d,treatment_probabilities=G,**roles)
    obs=d[['A','B','C']].values
    for k,rules in sets.items():
        n_=f"ey_regimen[{k}]"; t=truth(rules); fit=r.fits[k]
        qq=np.column_stack([[q(rules[j],g,w) for g,w in zip(G[:,j],W)] for j in range(3)])
        ob=lambda p:np.where(obs,p,1-p)
        num=ob(qq); 
        for j in range(3):
            if isinstance(rules[j],int): num[:,j]=1.
        den=np.cumprod(ob(G),1)
        foll=np.ones(n,bool)
        for j in range(3):
            if isinstance(rules[j],int): foll&=obs[:,j]==rules[j]
        # rows that left a label node are outside the product
        dn=np.abs(np.where(foll[:,None],fit.cumulative_numerator-np.cumprod(num,1),0)).max(); dd=np.abs(np.where(foll[:,None],fit.cumulative_unbounded-den,0)).max()
        lf=lt.fits[k]
        dl=np.abs(np.where(foll[:,None],lf.cumulative_numerator/lf.cumulative_unbounded-fit.cumulative_numerator/fit.cumulative_unbounded,0)).max()
        cl=max(np.abs(s1.clever-s2.clever).max() for s1,s2 in zip(lf.steps,fit.steps))
        print(k,"truth %.5f gf %.5f ltmle %.5f se %.5f/%.5f | num %.1e den %.1e ratio-v-ltmle %.1e clever-v-ltmle %.1e"%(t,r.psi(n_),lt.psi(n_),float(r.to_frame().loc[n_,"std_error"]) if 0 else r[n_].std_error,lt[n_].std_error,dn,dd,dl,cl))
