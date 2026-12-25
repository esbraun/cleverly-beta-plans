import sys,time,cProfile,pstats,warnings,json
warnings.simplefilter("ignore")
import numpy as np,pandas as pd
import cleverly
from cleverly.longitudinal import hazard as hz, hazard_backward as hb, LTMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
n,T,later=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); mode=sys.argv[4] if len(sys.argv)>4 else ''; prof=mode=='p'
sys.path.insert(0,'/tmp/x137')
if mode[:1]=='t':
    import walkproto; walkproto.hz._score_block=walkproto.block if mode[1:2]=='c' else walkproto._ob; import thr; thr.install(4)
if mode in('closed','fused'):
    import walkproto; walkproto.install(fuse='only' if mode=='fused' else False)
if mode in('new','check'):
    import walkproto; mx=walkproto.install(mode=='check')
r=np.random.default_rng(0); W=r.normal(size=(n,3)); f={f"W{j}":W[:,j] for j in range(3)}
A=r.binomial(1,1/(1+np.exp(-.4*W[:,0])))
f["A"]=A; alive=np.ones(n,bool); L=W[:,1].copy(); tv=[]; Y=[]; ev=np.zeros(n)
for t in range(1,T+1):
    if later and t>1:
        L=.6*L+.3*A+r.normal(size=n)*.7; f[f"L{t}"]=np.where(alive,L,np.nan)
    h=1/(1+np.exp(2.6-.4*L+.4*A)); e=alive&(r.random(n)<h); ev=np.maximum(ev,e); f[f"Y{t}"]=ev.copy(); alive&=~e; Y.append(f"Y{t}")
    tv.append([f"L{t}"] if later and t>1 else [])
df=pd.DataFrame(f)
calls=[]
ow=hz.walk_curve
def w(*a,**k):
    t0=time.perf_counter(); o=ow(*a,**k); calls.append(time.perf_counter()-t0); return o
hz.walk_curve=w; hb.walk_curve=w
ns=[0]; os_=hz._score_parts
def s(*a,**k): ns[0]+=1; return os_(*a,**k)
hz._score_parts=s
d=cleverly.CausalStudy
import inspect
from cleverly.longitudinal import LongitudinalData
est=LTMLE({"always":1,"never":0},outcome_learner=LogisticRegression(),**({"pseudo_learner":LinearRegression()} if later else {}),treatment_learner=LogisticRegression(),n_folds=2,random_state=0,survival_model="hazard",targeting="one_step",simultaneous=False)
p=cProfile.Profile()
t0=time.perf_counter()
if prof:p.enable()
res=est.fit(df,outcome=Y,treatment=["A"]+[None]*(T-1) if False else "A",baseline=["W0","W1","W2"],time_varying=tv if later else None)
if prof:p.disable()
wall=time.perf_counter()-t0
print(json.dumps(dict(n=n,T=T,later=later,wall=round(wall,2),walks=len(calls),walk_s=round(sum(calls),2),score_calls=ns[0])))
if prof: pstats.Stats(p).sort_stats("tottime").print_stats(22)

f=res.to_frame() if hasattr(res,'to_frame') else None
print(mode,np.array2string(f.select_dtypes('number').to_numpy().ravel()[:12],precision=17))
if mode=='check': print('max diff',mx)
