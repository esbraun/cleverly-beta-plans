import json,sys
def read(p):
    return {k:(n,t) for k,n,t in map(json.loads,open(p))}
j,m,b=map(read,sys.argv[1:])
assert len(j)==16 and j.keys()==m.keys()==b.keys()
for k,(n,t) in j.items():
    print(k,len(n), "MAIN", [q for q in n if n[q]!=m[k][0].get(q)], "BASE text", [q for q in t if t[q]!=b[k][1].get(q)],"BASE numbers", [q for q in n if n[q]!=b[k][0].get(q)])
    assert n==m[k][0]
