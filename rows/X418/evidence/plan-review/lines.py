"""What one line for clusters would leave unmarked. Reads screen2.py's rows. python lines.py < rows
Every other caution stays as it is. A row is silent when the rule and every other caution are silent."""
import sys,json,collections as C,math
R=[]
for l in sys.stdin:
    c,i,rows=json.loads(l)
    for r in rows:
        if "lost" in r or r["hit"] is None: continue
        codes={x[0] for x in r["codes"]}; R.append((tuple(c),i,r["name"],r["kind"],r["eff"],r["floor"],r["hit"],"few_clusters" in codes,bool(codes-{"few_clusters"}),bool(r["counts"]),r["value"]-r["truth"]))
print("shown rows",len(R),"fits",len({(r[0],r[1]) for r in R}))
cov=lambda s:"%5d rows cover %.3f"%(len(s),sum(r[6] for r in s)/len(s)) if s else "    0 rows"
rules={"today":lambda r:r[7],"none":lambda r:0}; rules.update({"line %d"%k:(lambda r,k=k:r[4]<k) for k in(10,15,20,30,40)})
print("\nrule      unmarked                      marked for clusters alone")
for n,f in rules.items():
    q=[r for r in R if not r[8]]; print("%-8s"%n,cov([r for r in q if not f(r)]),"  ",cov([r for r in q if f(r)]))
q=[r for r in R if not r[8]]
print("\nno other caution, by effective clusters"); B=((0,9),(9,15),(15,20),(20,30),(30,39.5),(39.5,99))
for a,b in B: print("%g to %g"%(a,b),cov([r for r in q if a<=r[4]<b]))
print("\nno other caution, 20 clusters or more, by kind and by family and design")
for key in (lambda r:r[3],lambda r:(r[0][0],r[0][1]),lambda r:("overlap counted",r[9])):
    for k in sorted({key(r) for r in q},key=str): print(k,cov([r for r in q if key(r)==k and r[4]>=20]),"| under 20",cov([r for r in q if key(r)==k and r[4]<20]))
print("\nworst targets, no other caution, 20 clusters or more, at least 60 rows")
g=C.defaultdict(list)
for r in q:
    if r[4]>=20: g[r[0][0],r[0][1],r[2],r[3]].append(r)
w=sorted((sum(r[6] for r in s)/len(s),len(s),k) for k,s in g.items() if len(s)>=60); print("targets",len(w),"under .90:",sum(x[0]<.9 for x in w)); [print("%.3f"%x[0],x[1],x[2]) for x in w[:14]]
