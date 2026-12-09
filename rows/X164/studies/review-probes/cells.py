import numpy as np, sys
sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X164/probes')
import _law5
ex=lambda x:1/(1+np.exp(-x))
# big draw for per-unit rates
d=_law5.draw(2_000_000, 5)
for reg,a in (("always",1),("never",0)):
    fol=np.ones(len(d),bool); w=np.ones(len(d)); ap=np.zeros(len(d))
    for t in range(1,6):
        A=d[f"A{t}"].values; L=d[f"L{t}"].values
        g=np.clip(ex(-0.2+0.5*np.nan_to_num(L)+0.4*ap-0.3*d.W.values),.1,.9)
        pa=g if a==1 else 1-g
        ret=1-ex(-3+0.5*np.nan_to_num(L))
        fol&=(A==a)&(d[f"C{t}"].values==1)
        w=w/(pa*ret)
        ap=np.nan_to_num(A)
    Y=d["Y5"].values
    s=fol.mean(); ww=w[fol]
    kish_frac=ww.sum()**2/(ww**2).sum()/len(d)
    y1=(Y[fol]==1).mean()
    print(f"{reg}: follow share {s:.4f}, Kish share {kish_frac:.4f}, P(Y5=1|follow) {y1:.3f}, max w {ww.max():.0f}, q99.9 w {np.quantile(ww,.999):.0f}")
    for n in (2000,8000,32000):
        m=s*n
        print(f"   n={n}: followers {m:.0f}, Y5=0 among followers {m*(1-y1):.0f}, per val fold {m/5:.1f} (Y5=0 {m*(1-y1)/5:.1f}), per train fold {m*.8:.0f}, weight-Kish {kish_frac*n:.0f}, P(followers<20)={__import__('scipy.stats',fromlist=['poisson']).poisson.cdf(19,m):.1e}")
