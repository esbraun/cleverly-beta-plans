import numpy as np
r=np.random.default_rng(352)
p=r.uniform(.01,.99,(100,2))
d=lambda x:x[:,0]-x[:,1]
h=1e-6
grad=np.array([(d(p+h*v)-d(p-h*v))/(2*h) for v in np.eye(2)]).T
print("max error %.2g, H=(2,1) mass %.9f"%(abs(grad-[1,-1]).max(),abs(grad[0]@[2,1])))
