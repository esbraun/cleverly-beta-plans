from pathlib import Path
exec(Path("scratch/three.py").read_text().split("try:u=fit()")[0])
from scipy.stats import binomtest
cover=[];shown=[]
try:
 for i in range(500):
  g=np.random.default_rng(345+i)
  a=g.integers(3,size=1200)
  f=pd.DataFrame(dict(A=a,Y=(a!=2)*g.binomial(1,.4,len(a)),W=g.normal(size=len(a))))
  r=fit()
  arm=[e for k,e in r.estimates.items() if '[1.' in k]
  shown.append(sum(e.supplies_inference for e in arm))
  cover.append([e.plugin_interval[0]<=0<=e.plugin_interval[1] for e in arm])
finally:TMLE._estimates_for=old
print(sum(shown),len(cover))
for s in np.sum(cover,axis=0):print(s,binomtest(int(s),len(cover)).proportion_ci())
