import os,runpy,contextlib,io,numpy as np
with contextlib.redirect_stdout(io.StringIO()): u=runpy.run_path(os.environ["PROBES"]+"/../probes/union.py")
F=u["F"];q=u["q"]
for g,mult in((F(1,2),F(2)),(F(3,4),F(2)),(F(3,4),F(8,3)),(F(1,4),F(2)),(F(1,3),F(1)),(F(9,10),F(3))):
  base=new=newshift=extra=0; save=[]
  for s,d,t,r in u["laws"]:
    b=mult/(s+t)
    if b>=1: continue
    full,f2,B=u["verify"](s,d,t,g,b); U=q*(s+d+t); S=r*(s+d+t)
    N=min(B,max(float(U),float(full),float(f2)**.5))
    base+=B<U-F(1,10**9); new+=N<U-F(1,10**9); newshift+=N<S-F(1,10**9); extra+=(N<S-F(1,10**9)) and not (B<S-F(1,10**9)); save.append(1-N/B)
  print("fitted g",g,"b",mult,"/(s+t): today below union",base,"counted rule below union",new,"below shift",newshift,"of which today is not",extra,"| mean allowance saved %.0f%%"%(100*np.mean(save)))
