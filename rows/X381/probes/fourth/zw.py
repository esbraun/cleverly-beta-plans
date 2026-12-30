"""Values on rows of no weight, a tiny positive mass, and the variance of the line at a high level."""
import numpy as np,warnings;warnings.simplefilter("ignore")
from sweep import hold
from cleverly import effect_curves as ec
from cleverly.inference.results import estimate_covariance
from tests.unit.test_score_silent_cells import frame,pattern
def rows(a): return np.array([[e.psi,e.plugin_std_error,(e.std_error if e.supplies_inference else np.nan)] for _,_,e in a.rows()])
for scale in ("difference","log_ratio"):
  worst=0;order=0;st=0
  for i in range(8):
    n=600;d=frame(pattern(n,0.,1.),seed=i);d.loc[400:,"wt"]=0
    s=.15+.25*d.W.to_numpy();rng=np.random.default_rng(i)
    run=hold(d,scale,weights="wt");z=.08+.22*d.W.to_numpy()**2
    s1=s.copy();s2=s.copy();z1=z.copy();s2[400:]=1e9*rng.normal(size=200);z1[400:]=7
    a,b=rows(run(s1,z)),rows(run(s2,z1));worst=max(worst,np.nanmax(abs(a-b)/a[:,1:2]))
  print(scale,"values on rows of no weight: max move in SE %.1e"%worst)
print("one row of tiny mass holds the only other value")
for m in (1e-3,1e-6,1e-12,1e-24,1e-40):
  d=frame(pattern(600,0.,1.),seed=1);d.loc[7,"wt"]=m;s=np.zeros(600);s[7]=1.
  for scale in ("difference","log_ratio"):
    try:
      run=hold(d.assign(S=d.W),scale,weights="wt"); a=run(s,.3*d.W.to_numpy())
      print(m,scale,a.status,[(k,round(e.psi,3),e.inference,e.support.label) for _,k,e in list(a.rows())[:3]])
    except Exception as x: print(m,scale,type(x).__name__,str(x)[:120])
print("line inside the data: relative error of the contraction against level/spread")
for i in range(3):
  s=pattern(1200,0.,1.);d=frame(s,seed=i);run=hold(d,"difference")
  ref=None;out=[]
  for L in (0,1e2,1e3,1e4,1e5,1e6,1e7,1e8):
    x=L+s;a=run(x,-s);g=np.array([1.,x[0]]);k=list(a.estimates)[1:3];c=estimate_covariance(a.estimates,k);v=g@c@g
    ref=ref or v;out.append("%.0e:%.1e"%(L,abs(v/ref-1)))
  print(i,out)
