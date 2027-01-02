import sys,json,gzip,warnings; warnings.simplefilter("ignore")
from joblib import Parallel,delayed
from tests.studies import caution_counts as cc
def one(l,i):
    warnings.simplefilter("ignore"); return l,i,json.loads(json.dumps(cc.draw(l,i,False),default=float))
K=int(sys.argv[1]); old={}
for line in gzip.open('samples.jsonl.gz','rt'):
    r=json.loads(line)
    if r['i']<K: old[r['law'],r['i']]=r['body']
new=Parallel(2)(delayed(one)(l,i) for l in cc.LAWS for i in range(K))
d={"covered":0,"fire":0,"codes":0,"limit":0,"counts":0}; n=0; ex=[]
import math
def close(a,b): return a==b or (a is not None and b is not None and math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-10))
for l,i,r in new:
    o=old[l,i]
    for k,e in r['estimates'].items():
        n+=1; p=o['estimates'][k]
        for f in("covered","fire"):
            if e[f]!=p[f]: d[f]+=1; ex.append((l,i,k,f,p[f],e[f],p['marks'],e['marks']))
        a,b=[{m[0] for m in x['marks']} for x in(p,e)]
        if a!=b: d['codes']+=1; ex.append((l,i,k,'codes',p['marks'],e['marks']))
print(n,d); print(*ex[:12],sep="\n")
