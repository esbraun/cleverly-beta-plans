import numpy as np, math
from scipy.stats import norm
Z99=2.5758; H=0.07; C=0.572
def rp(rho,R=4000,c=C):
    s=math.sqrt(c/R); return np.clip(norm.cdf((1+H-rho)/s-Z99)-norm.cdf((1-H-rho)/s+Z99),0,1)
rng=np.random.default_rng(7); k=27; laws=np.arange(k)%4; corr=0.5
s1=math.sqrt(C/4000); zb=norm.ppf(1-0.005/27)
def draw(trues, s):
    e=math.sqrt(corr)*rng.normal(size=4)[laws]+math.sqrt(1-corr)*rng.normal(size=k); return trues+s*e
def sim(trues,n=20000):
    trues=np.asarray(trues); run=float(np.prod(rp(trues)))
    cur=0; two=0; trig=0; nrep=[]
    for _ in range(n):
        r1=draw(trues,s1); d=np.abs(r1-1)
        nrep.append(int(np.sum(rp(r1)<0.9)))
        if np.all(d<=zb*s1): cur+=1
        else: continue
        zone=d>Z99*s1
        if zone.any():
            trig+=1
            # second stage: 12,000 more draws on the triggered laws, pooled 16,000
            r2=draw(trues, math.sqrt(C/12000)); pooled=(r1*4000+r2*12000)/16000
            tl=np.isin(laws, np.unique(laws[zone]))
            if np.all(np.abs(pooled[tl]-1)<=zb*math.sqrt(C/16000)): two+=1
        else: two+=1
    return round(cur/n,3), round(two/n,3), round(trig/n,3), round(run,3), round(np.mean(nrep),2), round(np.mean(np.array(nrep)>0),3)
print("cols: P(ready) current, P(ready) two-stage, P(stage2 triggered), run family pass, mean reported rows, P(any reported)")
for lab,tr in [("all 1",[1.0]*27),("one 0.97",[1.0]*26+[0.97]),("one 0.96",[1.0]*26+[0.96]),("one 0.95",[1.0]*26+[0.95])]:
    print(lab, sim(tr))
