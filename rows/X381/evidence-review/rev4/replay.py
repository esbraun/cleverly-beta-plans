import common as c,sys
sys.path.append('plans/rows/X381/probes/fifth')
from attack import *
law='rare events, log ratio'
def replay(i):
 d,x,b,t,r,kw=draw(law,np.random.default_rng([1000+i,list(LAWS).index(law)]),4000,0)
 s=.15+.25*x;calls=[];fn=ec.score_assessment
 ec.score_assessment=lambda *a,**k:calls.append((a,k))
 try:assess(d.assign(S=s,Z=s+.001*x).drop(columns='X'),**kw)
 finally:ec.score_assessment=fn
 (fit,data,_),k=calls[0]
 def run(eps,size):
  a=fn(fit,data,dict(S=s,Z=s+eps*(x+size*b)),**k)
  e=c.last(a)
  return e.psi/eps,e.plugin_std_error/eps,int(a.span['rank'])
 def pair(d):
  n=run(1e-10,d); w=run(.001,d)
  return (n[0]-w[0])/w[1],n,w
 base,n0,w0=pair(0)
 for d in [1e-4,3e-5]:
  try:now,n,w=pair(d)
  except ec.DataError:continue
  if abs(now-base)>.02:print(1000+i,d,'change',now-base,'near',(n[0]-n0[0])/w[1],'ranks',n0[2],n[2],w0[2],w[2])
for i in range(40):
 try:replay(i)
 except ec.DataError:continue
print('done')
