import sys,warnings; warnings.simplefilter("ignore")
sys.path[:0]=['/home/user/cleverly-tmle','/tmp/x276']
sys.argv=["x","none","0"]
from proto import *
import pandas as pd
# held wide panel of 5 nodes with censoring at node 1 (estimated), nodes 2..5 declared
f=S.law.sample(1000,90432,trial=True); rng=np.random.default_rng(1); n=len(f)
w={}; time=f.time.to_numpy(); ev=f.event.to_numpy()
c1=rng.random(n)<0.9
cols={"A":f.A.astype(float),"W1":f.W1,"W2":f.W2,"p1":f.p1,"p0":f.p0}
first=np.where(c1,99,1)            # node at which the unit is censored
cens=np.where((ev==0)&(time<5),time+1,99); first=np.minimum(first,cens)
evt=np.where((ev==1)&(time<first),time,99)
for t in range(1,6):
    if t>1: cols[f"q{t}"]=f[f"r{t-1}"]
    C_=np.where(evt<t,np.nan,(t<first).astype(float))
    cols[f"C{t}"]=C_
    cols[f"Y{t}"]=np.where(t<first,(evt<=t).astype(float),np.nan)
p=pd.DataFrame(cols)
print(p[[f"C{t}" for t in range(1,6)]].drop_duplicates()); print(f.head(3))
try:
    d=LongitudinalData.from_frame(p,outcome=[f"Y{t}" for t in range(1,6)],treatment="A",baseline=["W1","W2"],censoring=[f"C{t}" for t in range(1,6)],treatment_probabilities={"A":{1:"p1",0:"p0"}},censoring_probabilities={f"C{t}":f"q{t}" for t in range(2,6)})
except Exception as e:
    print(type(e).__name__,str(e)[:600]); raise SystemExit
s=S.settings("known"); s["max_iter"]=200; s["horizons"]=[5]
from cleverly.longitudinal.estimator import _known_nodes
print("held",d.treatment_held,_known_nodes(d))
r=C(S.law.ARMS,**s).fit(d); print(row(r)); print({k:v.held_factors for k,v in r.drift.items()})
