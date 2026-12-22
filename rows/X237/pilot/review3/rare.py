import numpy as np
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
rng=np.random.default_rng(3)
for J,b,p in ((500,2,.5),(500,2,.05),(200,5,.05),(200,20,.05),(200,20,.01)):
    c=np.repeat(np.arange(J),b); print("rows randomized independently, J,b,share treated",J,b,p,"gate fires",np.mean([gate([(a:=rng.random(J*b)<p)==0,a],c,np.full(J,float(b))) for _ in range(3000)]).round(4))
