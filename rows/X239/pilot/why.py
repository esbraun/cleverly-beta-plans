import sys; sys.argv=["x","4000","0","1"]
import warnings; warnings.simplefilter("ignore")
src=open("/tmp/x239/pilot2.py").read().split("n=int(sys.argv")[0]; exec(src)
f,_=c.draw_from_seed(c.THREE_ARM,4000,5)
r=fit(f,c.LAWS[c.THREE_ARM],None,"sat"); e=list(r.estimates.values())[0]; print(e.inference,e.support.reason)
# request invariance of the guarded and ordinary fits, reference change, ratio() vs direct rr, contrast vs direct ate
import numpy as np
for guard in ((),("Q","g")):
  for key in (c.BINARY,c.THREE_ARM):
    f,_=c.draw_from_seed(key,4000,5); law=c.LAWS[key]
    full=c.fit_cleverly(f,law,guard=guard,simultaneous=False); m=0
    for t in c.laws.REQUESTS[c.LAW_KEYS[key]]:
      s=c.fit_cleverly(f,law,guard=guard,request=(t,),simultaneous=False)
      m=max([m]+[abs(s.estimates[n].psi-full.estimates[n].psi)+abs(s.estimates[n].std_error-full.estimates[n].std_error) for n in s.estimates])
    ey=[n for n in full.estimates if n.startswith("ey")]
    a,b=("ey1","ey0") if law.arms==2 else ("ey[mid]","ey[high]"); sfx="" if law.arms==2 else "[mid vs high]"
    out=[]
    for k in("rr","or"):
      d=full.ratio(a,b,kind=k); e=full.estimates[k+sfx]; out.append((abs(d.psi-e.psi),abs(d.std_error-e.std_error),max(abs(np.array(d.ci)-np.array(e.ci)))))
    d=full.contrast(lambda v:v[0]-v[1],[a,b]); e=full.estimates["ate"+sfx]; out.append((abs(d.psi-e.psi),abs(d.std_error-e.std_error),max(abs(np.array(d.ci)-np.array(e.ci)))))
    print(guard,key,"request spread",m,"derived-vs-direct",out, "att?",)
    print({n:type(full.parameter_index).__name__ for n in ey[:1]} if hasattr(full,"parameter_index") else "no parameter_index")
