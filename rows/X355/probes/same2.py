"""shift() with a loading equals the per-unit form of rev 6 where no visit is a fitted tilt; and rev 6's binary tilt values."""
from base import *; import late
r=late.fit(late.draw(600,1),late.mk(.5,.3,.8),"iter"); f=next(x for x in r.fits.values() if x.regimen.label=="late"); d=z.CAP["data"]; p=z.CAP["plans"]["late"]; old.CAP.update(z.CAP)
g=np.random.default_rng(0); l=g.normal(size=d.n); c=z.cells_steps(d,p,f); u=old.by_steps(d,p,f).sum(1)
print("loading: shift",z.shift(c,d.weights,l),"mean |l| u",(np.abs(l)*u).mean(),"array equal",np.array_equal(z.by_steps(d,p,f),old.by_steps(d,p,f)))
