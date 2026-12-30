from both import *
for seed in range(3):
 s=pattern(1200,0.,1.)
 for fn in versions(frame(s,seed=seed)):
  rows=[]
  for x in (s,2**52+16*s,1.5*(2**52+16*s),1.7e18+4096*s,(1+2**-23*s).astype('f'),1+17*np.spacing(1.)*s):
   try:
    a=fn(S=x)
    g=np.array([1.,float(x[0])])
    e=smooth_contrast(a.estimates,lambda b:b@g,[I,B],n=len(s))
    rows.append(tuple(round(float(t),5) for t in (a[B].psi*np.ptp(x),e.psi,e.plugin_std_error)))
   except Exception as err:rows.append(type(err).__name__)
  print(seed,rows)
