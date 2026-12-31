import pickle,sys,re
from collections import Counter
R=lambda t:[r for p in range(4) for r in pickle.load(open(f"/tmp/w3/{t}{p}.pkl","rb"))]
B,N=R("base"),R(sys.argv[1]); c=Counter(); print(len(B),len(N)); bad=0; full=Counter(); why=Counter()
assert len(B)==len(N)
for x,y in zip(B,N):
    assert x[:2]==y[:2]
    if len(x)==4:
        c[x[2]]+=1
        if x[2]!="TAB":
            c["same err" if x==y else "ERR DIFF"]+=1; why[x[3]]+=1
        else: c["tab same" if x==y else "tab moved"]+=1
        continue
    _,_,n,exp,s0,i0,d0,c0,_=x; s1,i1,d1,c1,ex=y[4],y[5],y[6],y[7],y[3]
    if d0!=d1: c["NUMBERS MOVED"]+=1
    k="E" if exp is None else "C"
    if k=="E": ok=x==y
    else:
        want=s0 and not ex; ok=(s1==want) and (i1==("constant_node_plugin" if s0 and ex else i0)) and (c1==c0 if s1 else c1 is None)
        c["ex %s base %s new %s"%(ex,s0,s1)]+=1; full[tuple(x[8])]+=1
    if not ok:
        bad+=1; c["BAD cell %d"%x[0]]+=1
        if bad<14: print("BAD",x[:3],"base",x[4:6],x[6][0],x[6][3],"new",y[3:6],y[8])
print(c); print(full); print(why.most_common(6)); print("bad",bad)
