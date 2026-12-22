import warnings; warnings.simplefilter("ignore")
from collections import Counter
from tests.studies import canonical_composite_drtmle as c
for key in (c.BINARY,c.THREE_ARM):
  for n in (2000,3000,4000,8000):
    k=Counter(); ex=None
    for s in range(20):
      f,_=c.draw_from_seed(key,n,712+s); r=c.fit_cleverly(f,c.LAWS[key],guard=(),simultaneous=False)
      for m,e in r.estimates.items(): k[(m,e.support.label)]+=1
      if s==0: ex=r
    print(key,n,{m:k[(m,'supported')] for m in ex.estimates})
    if n==8000:
      e=list(ex.estimates.values())[-1]; print(e.support)
      N=[x for x in ex.estimates if x.startswith("ey")]
      for t in ("rr","or"):
        d=ex.ratio(N[1],N[0],kind=t); print(t,d.support.label,d.support.reason[:200])
      d=ex.contrast(lambda v:v[0]-v[1],N[:2]); print("contrast",d.support.label,d.support.reason[:200])
      g=c.fit_cleverly(f,c.LAWS[key],simultaneous=False); print("guarded",Counter((e.support.label,e.support.row) for e in g.estimates.values()))
      f,_=c.draw_from_seed(key,n,712)
      for q in (dict(interventions=None),):
        b=c.fit_cleverly(f,c.LAWS[key],guard=(),simultaneous=True).simultaneous; print("band",b.support.label,b.support.reason[:250])
