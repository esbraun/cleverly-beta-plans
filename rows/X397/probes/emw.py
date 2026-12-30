"""One-modifier projection, random folds and random rows of weight, kept when a fold is weightless and the fit runs."""
import sys; from lib import *; import cleverly
from sklearn.linear_model import LinearRegression
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
N,V,R=map(int,sys.argv[1:]); n=100; st=collections.Counter(); c={0:[],1:[]}; v={0:[],1:[]}; p={0:[],1:[]}; s=0; k=0
while k<R:
    s+=1; r=np.random.default_rng(s); f=r.permutation(np.arange(n)%V); on=np.zeros(n); on[r.permutation(n)[:N]]=1
    cnt=np.bincount(f[on>0],minlength=V)
    if cnt.min()>0 or np.any(cnt==1): continue
    k+=1; x=r.normal(size=n); a=np.arange(n)%2; y=5+a*(1+.5*x)+.5*x+r.normal(size=n)
    z=pd.DataFrame(dict(y=y,a=a,x=x,w=on))
    try: es=list(fit(z,f,q_bounds=(-7.,17.),outcome_learner=LinearRegression(),effect_modification=EffectModification(Linear(['x']),Modifiers(['x']))).estimates.values())
    except Exception as e: st[str(e)[:80]]+=1; continue
    for j,t in ((0,1.),(1,.5)):
        e=es[j]; st[j,e.inference]+=1
        if e.supplies_inference: p[j].append(e.psi); c[j].append(e.ci[0]<=t<=e.ci[1]); v[j].append(e.variance)
print(cleverly.__file__[5:15],'N',N,'V',V,dict(st),[(j,'simvar %.3f meanvar %.3f cover %d/%d'%(np.var(p[j]),np.mean(v[j]),sum(c[j]),len(c[j]))) for j in (0,1) if p[j]])
