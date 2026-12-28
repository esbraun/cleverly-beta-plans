# (1) static plan: order by the fitted chance of treatment, which every row has; (2) price of cuts / ranges when shares or g vary smoothly
exec(open('/tmp/x353/unequal.py').read().split("import sys")[0])
def law3(seed,D=300):
    r=np.random.default_rng([seed,1]); J=r.integers(2,5); p=r.dirichlet(np.ones(J)); g=np.exp(r.uniform(np.log(.003),np.log(.5),J)); d=np.exp(r.uniform(np.log(.003),np.log(.9),J)); N=r.choice([500,2000,8000])
    pe=float(np.exp(-(N*p*g*d).sum())); err=(p*d).sum()
    if pe<.002: return None
    m=r.poisson(N*p*g*(1-d),(D,J)); o=np.argsort(g); out=[]
    for mm in m:
        x=mm[o]; P=p[o]; a=x/g[o]/N; k=x.sum(); T=max(1,a.sum()); up=max(h(x[:j+1].sum())*max(P[:j+1].sum(),a[:j+1].sum()) for j in range(J))
        C=np.repeat(1/g,mm); ks=C.sum()**2/(C**2).sum() if k else 0; out.append((h(k)*T,up,ks))
    X=np.array(out); b=(err>X[:,:2]*(1+1e-9)); s=X[:,2:]>=20
    return np.r_[pe*(b&s).mean(0),pe*b.mean(0),np.median(X[:,1]/X[:,0])]
R=np.array([x for x in Parallel(3)(delayed(law3)(s) for s in range(3000)) if x is not None])
for i,nm in enumerate(["one limit","cuts from the least likely treated up"]): print(nm,"supported misses: worst %.3f  >.03 %d  >.05 %d | all >.03 %d"%(R[:,i].max(),(R[:,i]>.03).sum(),(R[:,i]>.05).sum(),(R[:,2+i]>.03).sum()),"length",round(np.median(R[:,4]) if i else 1,2))
r=np.random.default_rng(0)
print("price with smooth order, equal hazards: R over one limit (median, 95%)")
for m in (5,20,50,200):
    one=[];rg=[]
    H=np.array([h(j) for j in range(m+1)])
    for _ in range(300):
        c=np.sort(r.random(m)); # rows in share order uniform on mass 0..1, shares nearly equal
        ends=np.r_[c,1.]; cut=(H[:]*ends).max(); one.append(cut/H[m])
        E=np.r_[0,c,1.]; j=np.arange(m+2); G=E[None,:]-E[:,None]; J=j[None,:]-j[:,None]-1; ok=J>=0; rg.append((H[np.clip(J,0,m)]*np.where(ok,G,0)).max()/H[m])
    print(m,"cuts",np.round(np.quantile(one,[.5,.95]),2),"ranges",np.round(np.quantile(rg,[.5,.95]),2))
