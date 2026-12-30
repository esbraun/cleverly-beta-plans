import pickle,glob,sys,numpy as np
sys.path[:0]=['/tmp/r/p','.']
import hard,oracle as O
for i,t in enumerate(hard.CASES):
    f=sorted(glob.glob(f"/tmp/r/out/h{i}-*.pkl"))
    if len(f)<int(sys.argv[1]): continue
    o=sum((pickle.load(open(x,"rb")) for x in f),[]); ok=[r for r in o if len(r)>2]
    psi=np.array([r[1] for r in ok]); s=np.array([r[2] for r in ok]); h=np.array([r[3] for r in ok]); gs=np.array([r[5][0] for r in ok]); gh=np.array([r[5][1] for r in ok]); se=np.array([r[6] for r in ok]); al=np.array([r[7] for r in ok]); df=np.array([r[8] for r in ok])
    gs&=s; tr=O.truth(t); e=np.abs(psi-tr)
    print(f"\n{t}: draws {len(o)} fits {len(ok)} shown {s.sum()} lost {(s&~gs).sum()} ({(s&~gs).sum()/s.sum():.3%}) active {(al<1).mean():.3f} supported main {sum(l=='supported' for r in ok for l in r[4])}")
    crit=np.where(s,h/se[:,0],0); base=None
    for k,n in ((0,"main"),(1,"first"),(2,"guard"),(3,"sqrtw")):
        u=gs if n=="guard" else s; hw=np.where(gs,gh,0) if n=="guard" else crit*se[:,k]
        q=np.where(u,se[:,k]/np.median(se[:,k],0),0); c=((e<=hw)&u).sum(0)/u.sum(0); base=c if base is None else base
        r=np.sqrt((se[:,k]**2*u).sum(0)/u.sum(0))/np.array([psi[u[:,j],j].std() for j in range(len(tr))])
        print(f"  {n:6s} >5/10/30 {(q>5).sum()}/{(q>10).sum()}/{(q>30).sum()} max {q.max():.1f} cov {c.min():.4f}-{c.max():.4f} min change {(c-base).min():+.4f} ratio {r.min():.2f}-{r.max():.2f}")
    a=(al<1)[:,None]&s&gs; r=se[:,2]/se[:,0]; own=se[:,0]**2<=3.4142*se[:,1]**2+se[:,4]**2
    miss=lambda hw,m:(e>hw)[m].mean()
    print("  active, coefficient not itself oversized: n",(a&own).sum(),"SE guard/main quantiles .05 .5 .95",np.quantile(r[a&own],[.05,.5,.95]).round(2),"miss main/guard",round(miss(crit*se[:,0],a&own),4),round(miss(np.where(gs,gh,0),a&own),4))
    if (a&~own).any(): print("  active, oversized: n",(a&~own).sum(),"ratio",np.quantile(r[a&~own],[.05,.5,.95]).round(3),"miss main/guard",round(miss(crit*se[:,0],a&~own),4),round(miss(np.where(gs,gh,0),a&~own),4))
