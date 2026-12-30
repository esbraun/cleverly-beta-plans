import common as c,sys
sys.path.append('plans/rows/X381/probes/fifth')
from attack import *
from collections import Counter
law='rare events, log ratio'
counts=Counter()
def one(i):
 d,x,b,t,r,kw=draw(law,np.random.default_rng([i,list(LAWS).index(law)]),4000,3e-6)
 s=.15+.25*x;calls=[];fn=ec.score_assessment
 ec.score_assessment=lambda *a,**k:calls.append((a,k))
 try:assess(d.assign(S=s,Z=s+.001*x).drop(columns='X'),**kw)
 finally:ec.score_assessment=fn
 (fit,data,_),k=calls[0]
 def run(eps,size):
  SEEN.clear()
  try:a=fn(fit,data,dict(S=s,Z=s+eps*(x+size*b)) if eps else dict(S=s),**k)
  except ec.DataError as err:return str(err)[:60]
  e=c.last(a);p=c.target.pooled
  slope=np.mean((x+size*b)*(p.q_t*expit(-s)-p.q_r*expit(s)))
  return [a.span['rank'],a.span['columns'],a.status,e.support.label,e.supplies_inference,e.psi/(eps or 1),e.plugin_std_error/(eps or 1),slope,SEEN[:],e]
 u,v=run(1e-10,3e-6),run(.001,3e-6)
 counts[str(u[:5])]+=1
 if type(u)==str or type(v)==str:return
 gap=(u[5]-v[5])/v[6]
 if abs(gap)>.10:
  print(i,'events',d.Y[x!=0].sum(),'gap',gap)
  for name,q in [('near',u),('wide',v),('single',run(0,3e-6)),('zeroNear',run(1e-10,0)),('zeroWide',run(.001,0)),('larger',run(1e-10,3e-5))]:
   print(name,q if type(q)==str else q[:-1])
  print('interval',u[-1].ci if u[-1].supplies_inference else None,'support',str(u[-1].support)[:350])
for i in range(2000,2040):
 try:one(i)
 except Exception as ex:print(i,type(ex),str(ex)[:120])
print(counts)

