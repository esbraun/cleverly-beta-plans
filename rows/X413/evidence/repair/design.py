import sys, runpy
from pathlib import Path
sys.argv = ['check.py','retention.py','.1','.05','.3','.2']
runpy.run_path(str(Path(__file__).with_name('check.py')),run_name='__main__')
sys.argv=['pol.py']
runpy.run_path(str(Path(__file__).resolve().parents[1]/'build-review-2'/'pol.py'))
from more import *
r=np.random.default_rng(8); J=80; m=12; cl=np.repeat(np.arange(J),m); A=np.repeat(r.binomial(1,.5,J),m); x=r.normal(size=J*m); dc=pd.DataFrame(dict(X=x,A=A,cl=cl,Y=r.binomial(1,1/(1+np.exp(-x+.3*A)))))
for o in (dc,dc.sample(frac=1,random_state=1)):
    f,b,l=cap(lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate"),**{**opt,"g_bounds":(.01,.99)}).fit(o,id="cl",**kw).single())
    print('cluster', b)
