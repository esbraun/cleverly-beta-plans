from common import *
s=np.arange(n)%2
b=fit(d.assign(s=s),cv_evaluation=True,repeats=2,cols={'strata':'s'})
for k in [50,100,240]:
 hit=0
 cells=4*b.repeats[0].nuisance.folds.assignment+2*s+a
 for j in range(1000):
  table=np.bincount(cells[r.choice(n,k,False)],minlength=20).reshape(5,2,2)
  hit+=int(table.sum(1).all() and table.sum(2).all() and not table.all())
 print(k,hit)
for m,h in [(30,1),(30,3),(4,3),(2,1),(1,3)]:
 y=np.random.default_rng(12).normal(size=(5,m,2))[h:]
 D=np.diff(y.mean(1)).ravel(); N=y.size
 S=y.var(1,ddof=1).sum()/m/(5-h)**2 if m>1 else 0
 print(m,h,D.var(),S,(S+D.var()/(N-1))*10*m/(10*m-1))
