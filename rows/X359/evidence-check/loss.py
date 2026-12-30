import re,sys
from collections import defaultdict
C=None;key=None;D={}
for l in open(sys.argv[1]):
    if l.startswith("####"): C=l.strip()[-1]
    m=re.match(r"(\w+) (\w+) (\w+) (\d+):",l)
    if m: key=m.groups()
    m=re.match(r"\s+all\s+(\w+)\s+cover ([\d. ]+)\|.*spread/tmle ([\d. ]+)\|",l)
    if m: D[C,key,m[1]]=([float(x) for x in m[2].split()],[float(x) for x in m[3].split()])
for n in ("100","300","1000"):
  for k in ("cubic","linear"):
    for C in "01":
      for a in ("shift","add","lin"):
        L=[(x-y,key[:2],j) for (c,key,q),v in D.items() if c==C and q==a and key[2:]==(k,n) for j,(x,y) in enumerate(zip(D[C,key,"tmle"][0],v[0]))]
        S=[x for (c,key,q),v in D.items() if c==C and q==a and key[2:]==(k,n) for x in v[1]]
        print(n,k,"clip" if C=="1" else "raw",a,"mean loss of coverage %.4f, worst %.3f %s | spread/tmle mean %.3f max %.3f"%(sum(x[0] for x in L)/len(L),*max(L)[:1],max(L)[1:],sum(S)/len(S),max(S)))
