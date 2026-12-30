"""Add up the four parts su.0 to su.3 in the folder argv[1]."""
import sys,glob,ast,re,numpy as np
from collections import Counter,defaultdict
C=Counter();M=defaultdict(list)
for f in glob.glob(sys.argv[1]+"/su.[0-3]"):
    for l in open(f):
        m=re.match(r"([CM]) (\(.*\)) (.*)$",l)
        if not m:
            m=None; print("?",l[:150]); continue
        if m[1]=="C": C[ast.literal_eval(m[2])]+=int(m[3])
        else:
            i=l.index("))")+2; M[ast.literal_eval(l[2:i])]+=[float(x) for x in l[i:].split()]
for k,v in C.items():
    if v: print(k,v)
for k,v in M.items(): print(k,"median/max move in SE",np.round([np.median(v),max(v)],4))
