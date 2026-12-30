"""Two outputs of sweep.py, today's version first: who gains and who loses `supported`, and failures."""
import json,sys
from collections import Counter
A,B=(json.load(open(f)) for f in sys.argv[1:3]); C=Counter(); T=Counter()
for k in A:
    for q,x in A[k].items():
        y=B[k][q.replace("old","new")]; name=q.split("|")[0]; T["fits"]+=1
        T["fails today"]+=x[0]=="failed"; T["fails new"]+=y[0]=="failed"
        T["gains"]+=y[0]=="supported"!=x[0]; T["loses"]+=x[0]=="supported"!=y[0]
        if name in ("binary","binary .3","three","three affine"): T["redundant pairs, rank differs"]+=x[1]!=y[1]
        if x[0]=="supported"!=y[0]: print(k,name,x[:3],y[:3])
print(dict(T))
