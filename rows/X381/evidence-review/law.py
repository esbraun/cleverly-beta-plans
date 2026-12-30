import numpy as np
from scipy.special import expit,ndtr
s=np.array([.1,1.,4.])
e=expit(2*s)
v=s*(e-.5)
h=np.cross(v,np.ones(3))
h=h/h.max()
print(h)
for f in (np.ones(3)*.5,np.array([.65,.18,.8])):
 for w in (f,f+.42*h):
  def J(x):return np.mean(s*s*e*(1-e)*x)
  print(f,w,J(f),J(w),J(f)/J(w),2*ndtr(1.96*J(f)/J(w))-1)
