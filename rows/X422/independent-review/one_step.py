import sys; sys.path[:0]=[__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','probes')]
from base import draw, fit
import numpy as np
for n,o in ((600,.5),(200,.5),(1000,2),(200,2)):
  for known in (True,False):
    for form in ('targeted','one_step'):
      m=[]
      for i in range(20):
        d,p=draw(i,n,o)
        a,b=[fit(d.assign(Y=d.Y+c),p,known,form=form)[0].estimates['ate'] for c in (0,7)]
        m.append(abs(a.psi-b.psi)/(a.std_error if known else 1))
      print(n,o,'declared, in SE' if known else 'estimated, absolute',form,'median %.1e max %.1e'%(np.median(m),max(m)),flush=True)
