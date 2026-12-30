"""The closing read's row cut over tied covariate values: a whole group switches at the training mean."""
import numpy as np
r=np.random.default_rng(369)
for J in (100,300,1000):
 k=J//5; z=r.standard_normal((50000,5))*np.sqrt(k); s=np.where(z.sum(1,keepdims=True)-z<0,1,-1); err=(z*s).sum(1)/J
 se=np.sqrt((1-1/J)*r.chisquare(J-5,len(z)))/(5*(k-1)); print(J,(abs(err)<1.96*se).mean(),se.mean()/err.std())
