# Inverse-weight member: chi-square reference at floors 10 and 20 vs the redraw reference
# (D* ~ Bernoulli(s), groups fixed since they are label-free) at floor 10.
# usage: iwref.py MODE R seed c [n]   MODE in {oracleL0, oracleL1, learnL1}
import sys, numpy as np
from scipy.stats import chi2
from scipy.special import expit
sys.path.insert(0, "/home/user/cleverly-tmle/src")
from cleverly.validation._weight_calibration import groups, member
mode=sys.argv[1]; R=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3])); c=float(sys.argv[4]); n=int(sys.argv[5]) if len(sys.argv)>5 else 2000
B=3200
def wald(d,s,code,G):
    w=np.ones_like(s); x=d/s-1; M=np.bincount(code,weights=x,minlength=G); V=np.bincount(code,weights=(1-s)/s,minlength=G)
    return float(np.sum(M*M/V)), V
def redraw_p(d,s,code,G,W,V):
    oh=np.zeros((s.size,G)); oh[np.arange(s.size),code]=1/s[:,None].ravel()
    base=np.bincount(code,minlength=G).astype(float)
    k=0
    for b0 in range(0,B,800):
        bb=min(800,B-b0); Ds=(rng.random((bb,s.size))<s).astype(float)
        M=Ds@oh-base; Ws=(M*M/V).sum(1); k+=(Ws>=W).sum()
    return (1+k)/(B+1)
if mode!="oracleL0":
    from sklearn.linear_model import LogisticRegression
out={k:[] for k in ("c10_1","c20_1","r10_1","c10_0","c20_0","r10_0","g10","g20")}
for r in range(R):
    W1,W2=rng.standard_normal((2,n)); lp=-1+0.8*(W1+W2)+(c*W1*W2 if mode!="oracleL0" else 0)
    pi=expit(lp); A=(rng.random(n)<pi).astype(float)
    if mode.startswith("oracle"): s=pi
    else:
        X=np.column_stack([W1,W2]); s=np.empty(n); f=rng.permutation(n)%10
        for k in range(10):
            tr=f!=k; s[~tr]=LogisticRegression(C=np.inf,max_iter=2000).fit(X[tr],A[tr]).predict_proba(X[~tr])[:,1]
    w=np.ones(n)
    for arm,(d,sc) in (("1",(A,s)),("0",(1-A,1-s))):
        for fl in (10,20):
            code=groups(sc,w,fl); G=code.max()+1
            Wst,V=wald(d,sc,code,G); p=chi2.sf(Wst,G)
            out[f"c{fl}_{arm}"].append(p)
            if arm=="1": out[f"g{fl}"].append(G)
            if fl==10:
                out[f"r10_{arm}"].append(redraw_p(d,sc,code,G,Wst,V))
    if r==0:
        t=member("p","propensity","1","estimated",A,s,w,None,bound=(0.,1.),clipped=np.zeros(n,bool),floor=10.0)
        assert abs(t.p_value-out["c10_1"][0])<1e-10, (t.p_value,out["c10_1"][0])
o={k:np.array(v) for k,v in out.items()}
lv=0.0125
print(f"{mode} c={c} n={n} R={R}: groups f10 {o['g10'].mean():.2f} f20 {o['g20'].mean():.2f}")
for arm in "10":
    print(f"  arm {arm} at {lv}: chi2 f10 {np.mean(o['c10_'+arm]<lv):.4f}  chi2 f20 {np.mean(o['c20_'+arm]<lv):.4f}  redraw f10 {np.mean(o['r10_'+arm]<lv):.4f} | at 0.05: {np.mean(o['c10_'+arm]<.05):.4f} {np.mean(o['c20_'+arm]<.05):.4f} {np.mean(o['r10_'+arm]<.05):.4f}")
fam=lambda a,b: np.mean((o[a]<lv)|(o[b]<lv))
print(f"  any arm at {lv}: chi2 f10 {fam('c10_1','c10_0'):.4f} chi2 f20 {fam('c20_1','c20_0'):.4f} redraw f10 {fam('r10_1','r10_0'):.4f}")
