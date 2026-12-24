import sys,time,cProfile,pstats,numpy as np,pandas as pd,warnings
warnings.simplefilter("ignore")
from cleverly.longitudinal import LongitudinalData
from cleverly.longitudinal import panel as P
n,T,p=map(int,sys.argv[1:4]); r=np.random.default_rng(0)
f={"id":np.repeat(np.arange(n),T),"t":np.tile(np.arange(T),n)}
for j in range(p): f[f"W{j}"]=np.repeat(r.normal(size=n),T)
for j in range(5): f[f"L{j}"]=r.normal(size=n*T)
f["A"]=r.binomial(1,.5,n*T); f["Y"]=np.repeat(r.normal(size=n),T)
df=pd.DataFrame(f)
pr=cProfile.Profile() if len(sys.argv)>4 else None
t=time.perf_counter()
if pr: pr.enable()
d=LongitudinalData.from_long_panel(df,unit="id",time="t",treatment="A",baseline=[f"W{j}" for j in range(p)],time_varying=[f"L{j}" for j in range(5)],outcome="Y")
if pr: pr.disable()
print(n,T,p,round(time.perf_counter()-t,2),flush=True)
if pr: pstats.Stats(pr).sort_stats("tottime").print_stats(8)
