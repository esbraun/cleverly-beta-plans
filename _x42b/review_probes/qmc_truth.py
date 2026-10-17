# Independent truth: transcription of the plan's law table, no import of tests/.
# Rule: randomized Sobol QMC over (W, uA1, uA2, uA3), exact sum over the 8 engagement paths.
import numpy as np, itertools, sys
from scipy.stats import norm, qmc
from scipy.special import expit
SD=1.5; WB=2.5
lo=lambda l: 4+2*l; hi=lambda l: 8+2*l; ce=lambda l: 6+2*l
def tn_ppf(u, m, a, b):
    A=norm.cdf((a-m)/SD); B=norm.cdf((b-m)/SD); return m+SD*norm.ppf(A+u*(B-A))
def up(f): return lambda a,l: np.where(a<hi(l)/f, f*a, a)
down=lambda a,l: np.where(a<lo(l)/0.85, a, 0.85*a)
ident=lambda a,l: a
PL={"nat":ident,"up":up(1.12),"down":down,"up6":up(1.06),"up25":up(1.25)}
def value(d, U):
    w=norm.ppf(norm.cdf(-WB)+U[:,0]*(norm.cdf(WB)-norm.cdf(-WB)))
    ey=np.zeros(len(w)); er=np.zeros(len(w))
    for path in itertools.product((0.,1.),repeat=3):
        wt=np.ones(len(w)); gap=np.zeros(len(w)); lprev=0.; lag=np.zeros(len(w))
        for t,l in enumerate(path):
            p=expit(0.3+0.6*w-0.35*gap+0.8*lprev); wt=wt*(p if l else 1-p)
            m=ce(l)+0.3*gap+0.3*w
            a=tn_ppf(U[:,t+1], m, lo(l), hi(l)); a=d(a,l)
            g=a-ce(l)
            if t<2: lag=lag+g
            gap=g; lprev=l; alast=a
        py=expit(0.5-0.45*gap+0.9*lprev+0.3*w-0.1*lag)
        ey+=wt*py; er+=wt*py*alast
    return ey, er
m=int(sys.argv[1]) if len(sys.argv)>1 else 20
reps=8
res={k:[] for k in PL}
for r in range(reps):
    U=qmc.Sobol(4, scramble=True, seed=777+r).random_base2(m)
    for k,d in PL.items():
        ey,er=value(d,U); res[k].append((ey.mean(), er.mean()))
out={}
for k in PL:
    a=np.array(res[k]); out[k]=a.mean(0); print(k, "EY %.6f (+-%.1e)  ER %.5f (+-%.1e)"%(a[:,0].mean(), a[:,0].std(ddof=1)/np.sqrt(reps), a[:,1].mean(), a[:,1].std(ddof=1)/np.sqrt(reps)))
for k in ("up","down","up6","up25"):
    a=np.array(res[k])-np.array(res["nat"])
    print("ate",k,"Y %.6f (+-%.1e)  R %.5f (+-%.1e)"%(a[:,0].mean(),a[:,0].std(ddof=1)/np.sqrt(reps),a[:,1].mean(),a[:,1].std(ddof=1)/np.sqrt(reps)))
