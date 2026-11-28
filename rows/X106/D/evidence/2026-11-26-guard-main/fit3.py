exec(open("/tmp/claude-0/-home-user/a566da4c-fe1a-5ac4-a07a-9e55c3b3a005/scratchpad/fit2.py").read().split("def solve")[0])
def ntr(c): return c.n*(c.folds-1)/c.folds if c.folds>1 else c.n
T={"k0":lambda c:1.0,"rb2":lambda c:ntr(c)*c.bins**2,"rb":lambda c:ntr(c)*c.bins,"rTb2":lambda c:ntr(c)*c.n_times*c.bins**2,"rTb":lambda c:ntr(c)*c.n_times*c.bins}
def solve(terms,train,floor=1.0):
    A=[];b=[];obj=np.zeros(len(terms))
    for k,c,p,rise,bare in rows:
        if k not in train: continue
        x=np.array([MARGIN*T[t](c) for t in terms])
        A.append(-x); b.append(bare-MARGIN*p)
        if rise: A.append(-x); b.append(bare-floor*rise)
        obj+=x/p+ (x/rise if rise else 0)
    return linprog(obj,A_ub=A,b_ub=b,bounds=[(0,None)]*len(terms)).x
for terms in [("k0","rb2","rb"),("k0","rb2","rTb"),("k0","rTb2","rTb"),("rb2","rb"),("k0","rb2")]:
    x=solve(terms,("fit",))
    print(terms,["%.3g"%v for v in x])
    tr=[];rr=[]
    for k,c,p,rise,bare in rows:
        pred=bare+MARGIN*sum(v*T[t](c) for v,t in zip(x,terms))
        print("   %s traced %.2f rss %.2f n%d T%d F%d b%d"%(k,pred/p,pred/rise,c.n,c.n_times,c.folds,c.bins))
