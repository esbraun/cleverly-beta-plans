"""rev 6 against the corrected prototype on fits of cost5, harm5, horizon5 and detect laws."""
import sys, importlib.util, base, proto3 as z, cost5, harm5, numpy as np
old=base.old; R=[]; orig=z.read
def both(res,X=None,learner=z.lr):
    a=orig(res,X,learner); old.CAP.clear(); old.CAP.update(z.CAP); b=old.read(res,X,learner); R.append(max([abs(x[4]-y[4]) for x,y in zip(a,b)]+[0])); D.append(max([abs((x[4]>=.5)*1.-(y[4]>=.5)) for x,y in zip(a,b)]+[0])); return a
z.read=both
what=sys.argv[1]
for m in ("iter","hazard"):
  R.clear(); D=[]
  if what=="cost":
    for G in ((-1,.5,2),(-1.5,1,3)):
      for T in (3,4,5):
        for q in ((.5,0),(.9,0)):
          for s in range(2): cost5.one((G,T,300,q,m,s)); 
  elif what=="harm":
    for v in (.12,.4): [harm5.one(("L",300,v,m,s)) for s in range(4)]
    for v in (0.,.2): [harm5.one(("F",500,v,m,s)) for s in range(4)]
  print(what,m,"fits",len(R),"largest difference of B",max(R),"changed decisions",sum(D),flush=True)
