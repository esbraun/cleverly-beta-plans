from c import *; import c
def dec(x,k):
    a=[x[:,1]]+([x[:,2]] if x.shape[1]>2 else [])
    if x.shape[1]==5: a.append(np.where(x[:,4]==1,2,x[:,3]))
    return np.c_[tuple(a)][:, :k]
c.DEC=dec; nc=lambda k:{1:2,2:3,3:5}[k]
F=lambda *x:Incremental({i:float(v) for i,v in enumerate(x)})
def law(s,n,holes,wt=True,rare=None):
    g=np.random.default_rng(s); w=g.integers(0,3,n); a=(g.random(n)<(.3+.2*w if rare is None else np.where(w==0,1-rare,.5))).astype(int); b=(g.random(n)<ex(-.6+.5*w*(1-a)+.8*a)).astype(int)
    l=np.c_[np.zeros(n),-.4+.5*w*b-.7*a*w,.3*w-.2+.6*a*(1-b)]; p=np.exp(l)
    for (h1,h2,v) in holes: p[(a==h1)&(b==h2),v]=0
    p/=p.sum(1,keepdims=True); t=(g.random(n)[:,None]>p.cumsum(1)).sum(1)
    d=pd.DataFrame(dict(W=w,A1=a,A2=b,A3=t,Y=(g.random(n)<.2+.1*w).astype(int)))
    d["wt"]=(np.where(t==1,3.,1.)*g.uniform(.4,1.6,n)*(g.random(n)>.05)) if wt else 1.
    return d
A=dict(outcome="Y",treatment=["A1","A2","A3"],baseline=["W"],weights="wt")
H=[(0,1,2),(0,0,1),(1,0,0)]
T=lambda a,b,cc:DynamicRegimen("q",(Incremental(a),Incremental(b),F(*cc)))
if __name__=="__main__":
    d=law(1,3000,H)
    for tn,tl in (("const",DummyClassifier()),("logit",lr()),("sat",type("S",(O,),{})())):
        for od in ((2.,.5,(1,4,2)),(1.,1.,(1,1,1)),(4.,3.,(1,.3,5)),(3.,.3,(1,1,1))):
            compare(f"3 tilts wt {tn} {od}",d,T(*od),tl,nc,**A)
