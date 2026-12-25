"""Finding 4: the same data with and without an id column that names every row its own cluster."""
from common import *
def panel(thin=12, n=2000, seed=0, binary=False):
    r = np.random.default_rng(seed); w = r.normal(size=n); a1 = r.integers(0,2,n); a2 = r.integers(0,2,n)
    e = np.flatnonzero(a1==1); a2[e]=0; a2[r.choice(e,thin,replace=False)]=1; l2 = r.normal(size=n)
    y = w+l2+a1+.5*a2+r.normal(size=n)
    if binary: y = (r.random(n) < .3+.1*a2).astype(float)
    return pd.DataFrame(dict(W=w,A1=a1,L2=l2,A2=a2,Y=y,id=np.arange(n)))
one = lambda v: float(v[0]); diff = lambda v: float(v[0]-v[1])
if __name__ == "__main__":
  for binary in (False, True):
    for thin in (8, 12):
      d = panel(thin, binary=binary); fam = "binomial" if binary else "gaussian"
      a, b = fit(d, family=fam), fit(d, family=fam, id="id")
      print(f"--- binary={binary} thin={thin}")
      for tag, r in (("no id", a), ("singleton id", b)):
        print(show(r[MODIFIER], tag+" named")); print(show(r.contrast(one,[MODIFIER]), tag+" identity"), r.contrast(one,[MODIFIER]).pvalue)
        print(show(r.contrast(diff,["ey_regimen[always]","ey_regimen[never]"]), tag+" levels"))
