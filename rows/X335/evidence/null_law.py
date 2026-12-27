import sys,time,warnings; warnings.filterwarnings("ignore")
import tests.studies._learned_regimen_law as L
L.Y_BLIP2=(0,0,0);L.Y_BLIP1=(0,0);L.L2_MEAN=(.5,.2,0.)
E1=L.LABEL if hasattr(L,"LABEL") else L.ESTIMAND
import numpy as np
from scipy.special import expit
rng=np.random.default_rng(0);m=20_000_000
w=rng.uniform(-1,1,m);w2=rng.integers(0,2,m);l=.5*w+.2*w2+rng.standard_normal(m)
t=expit(-.2+.6*w-.2*w2+.3*l).mean()
s0=int(sys.argv[1]);t0=time.time();out=open(f"reg{s0}.csv","w")
print(t,file=out)
i=0
while time.time()-t0<float(sys.argv[2]):
    r=L.fit(L.draw(2000,s0*100000+i),"declared",i); e=r.estimates[E1] if hasattr(r,"estimates") else r[E1]
    lo,hi=e.ci
    if i==0: print(getattr(e,"support",None),file=sys.stderr)
    print(e.psi,e.std_error,lo,hi,sep=",",file=out,flush=True); i+=1
