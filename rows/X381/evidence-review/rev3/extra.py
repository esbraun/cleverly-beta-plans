from common import *
import common as c
from probe import loss,law
def cover():
 for n,m in [(4000,80),(20000,20)]:
  out={}
  for i in range(691,691+m):
   run,w,b,s=setup(i,n,False,3,strong=True)
   for scale in scales:
    for eps in (1e-10,1e-6):
     frac=.002
     z=s+eps*(1-frac+frac*(2*b-1))
     truth,sd=law(scale,eps,frac,True)
     key=(scale,eps)
     c.met=(0.,0.)
     try: a=run(scale,s,z)
     except ec.DataError as x:
      assert 'too close' in str(x)
      continue
     e=last(a)
     out.setdefault(key,[]).append([a.span['rank'],*c.met,(e.psi-truth)/e.plugin_std_error,e.plugin_interval[0]<=truth<=e.plugin_interval[1]])
  for key,rows in out.items():print(n,key,len(rows),'rank delta eq z cover',np.mean(rows,0),'max',np.max(rows,0))
def recal():
 grid=(np.arange(40000)+.5)/20000-1
 t=expit(-.1+.6*grid+.8*(abs(grid)>.5));r=expit(-.4+.6*grid)
 s0=expit(.8*grid)
 for scale in scales:
  rows=[]
  for i in range(1501,1561):
   run,w,b,s=setup(i)
   x=expit(.8*w);y=expit(.8*w+1e-10)
   truth,sd=loss(s0,expit(.8*grid+1e-10)-s0,scale,t,r)
   try: a=run(scale,x,y);ref=0
   except ec.DataError as ex:
    assert 'too close' in str(ex)
    ec._pair_holds=lambda *a:True
    a=run(scale,x,y);ref=1
    ec._pair_holds=observe
   e=last(a)
   rows.append([ref,*c.met,e.plugin_std_error*np.sqrt(1200)/sd,e.plugin_interval[0]<=truth<=e.plugin_interval[1]])
  print('recal',scale,np.mean(rows,0))
recal()
cover()
