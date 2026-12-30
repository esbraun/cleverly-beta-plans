import numpy as np
def read(f):return [l.split() for l in open("scratch/"+f+".txt")]
a,b=read("oldordinary"),read("newordinary")
for x in [a,b]:
 print("supported,failed",sum(r[3]=="1" for r in x),sum(r[4]=="0" for r in x))
for x,y in zip(a,b,strict=True):
 assert x[:3]==y[:3]
 if x[3]=="1" and y[3]=="0" or x[4]!="0" and y[4]=="0":print("loss",x[:7],y[:7])
 if x[3]==y[3]=="1" and x[5]==y[5]=="0":
  p,q=[np.array(r[7:],float).reshape(-1,2) for r in [x,y]]
  if np.max(abs(p-q)/q[:,1:])>1e-6:print("move",x[:7],y[:7],np.max(abs(p-q)/q[:,1:]))
