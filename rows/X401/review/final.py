"""The sized rule (3/m, cap 1/4, no netting, >.10 withholds) on Codex's own draws. args: kind"""
from adv import *
from both import panel
from check import sample, exposed
warnings.simplefilter("ignore"); kind=sys.argv[1]; c=Counter()
if kind=="hard":
    for i in range(200,3200):
        d=panel(i)
        if d.Y2[d.B==1].sum() or d.A[d.B==1].nunique()!=2: continue
        r=fit(d,SDR)
        for n,tr in (("msm_regimen[a]",.0432),("msm_regimen[intercept]",1-.8*.999)):
            e=r.estimates[n]; c[n,"withholds" if ushare(r,n)>.1 else "shows",bool(e.ci[0]<=tr<=e.ci[1])]+=1
else:
    cls=SDR if kind=="sdr" else IPSI
    for i in range(int(sys.argv[2])):
        d=sample(i)
        if not exposed(d): continue
        r=fit(d,cls,tilt=cls is IPSI); n="msm_regimen[a]"; e=r.estimates[n]
        if not e.supplies_inference: c[e.inference]+=1; continue
        c["withholds" if ushare(r,n)>.1 else "shows",bool(e.ci[0]<=-.152<=e.ci[1])]+=1
print(sys.argv[1:],{str(k):v for k,v in c.items()})
