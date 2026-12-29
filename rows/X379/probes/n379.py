from scipy.special import expit
import numpy as np
import cleverly.learners.parametric as p
for seed in range(50):
 rng=np.random.default_rng(seed); w=rng.normal(size=400); q=expit(-4+.1*w)[:,None]; a=rng.binomial(1,expit(w))
 m=p.ParametricMechanism()
 try:m.fit(q,a)
 except Exception as e:
  z=m.design_matrix(q)
  u=z[:,1]-z[:,1].mean()
  b,d=p.logistic_newton(np.vander(u,4,increasing=True),a,np.ones(400),label="retry")
  print(seed,e,d)
  print('transitions',np.count_nonzero(np.diff(a[w.argsort()])))
  try:m.fit(q,(w>0).astype(float))
  except Exception as x:print(x)
  break
