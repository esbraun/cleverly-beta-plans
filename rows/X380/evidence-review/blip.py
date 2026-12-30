import sys,pickle,warnings,numpy as np
sys.path[:0]=["/tmp/r/p","/tmp/r/wt","/home/user/cleverly-tmle/src"]
warnings.simplefilter("ignore")
import guard as G
from guard import L
from tests.studies import two_fold as S,two_fold_laws as laws
import cleverly; assert "/home/user/cleverly-tmle/src" in cleverly.__file__
cell=laws.CELLS["blip:cs"]; T=laws.truths(cell); K=S.K if hasattr(S,"K") else None
sd=lambda c:np.sqrt(np.maximum(np.diag(c),0)); log=[]
def spy(p,j,n,**k):
    a=G.REAL(p,j,n,**k); raw=L.first_order_curve(p,j,n,k.get("fixed")); b,f,t,al=G.stats(a,raw,k); g=G.apply(a,raw,k,al)
    log.append((sd(b),sd(f),sd(G.cov(g.curve,k)),sd(t),al)); return g if GUARD else a
def one(d,folds,split,guard):
    global GUARD; GUARD=guard; log.clear(); G.install(spy)
    seed=S.seed("gated","blip:cs",d)
    r=laws.fit(cell,laws.draw(cell.law,seed).frame,folds,S.seed("gated","blip:cs",d,folds,split),1)
    return [(k,e.psi,e.plugin_std_error,e.supplies_inference,e.support.label,e.ci if e.supplies_inference else (np.nan,)*2) for k,e in r.estimates.items() if k in T],list(log)
if __name__=="__main__":
    if sys.argv[1]=="named":
        for d,s in ((227,1),(2720,1),(2543,3),(450,3)):
            for g in (0,1):
                e,l=one(d,2,s,g); print(d,s,"guard" if g else "main",[f"{k}: {p:.3f} se {x:.3g} {'shown' if y else '-'} {b}" for k,p,x,y,b,c in e if 1])
            for c in l: print("   main",c[0].round(3),"first",c[1].round(3),"guard",c[2].round(3),"T",c[3].round(3),"a",c[4])
    else:
        folds,lo,hi=map(int,sys.argv[2:5]); o=[]
        for d in range(lo,hi):
            try:
                m=one(d,folds,0,0); o.append((d,m,one(d,folds,0,1) if min(c[4] for c in m[1])<1 else m))
            except Exception as x: o.append((d,repr(x)[:80]))
        pickle.dump(o,open(f"/tmp/r/out/b{folds}-{lo}.pkl","wb"))
