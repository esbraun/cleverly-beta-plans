import json,numpy as np
from scipy.stats import beta,binom
KEYS=4; T={'rare10':(0,2),'rare11':(2,3),'r04b':(0,2)}
P={}
for law,ts in T.items():
    for q in ts:
        h=m=0
        for f in ([f'/tmp/x231/{law}.json'] if law!='r04b' else [])+[f'/tmp/x231/p2_{law}.json']:
            r=[x['e']['hc2'][q][2] for x in json.load(open(f)) if 'e' in x];h+=sum(r);m+=len(r)
        P[law,q]=(h,m)
print({k:(v[1],round(v[0]/v[1],4)) for k,v in P.items()})
rng=np.random.default_rng(1)
for R in (30000,60000,90000,120000):
    k=np.arange(int(.93*R),int(.98*R)); lo=beta.ppf(.005,k,R-k+1);hi=beta.ppf(.995,k+1,R-k);ok=k[(lo>=.94)&(hi<=.97)];a,b=ok[0],ok[-1]
    f=lambda p:binom.cdf(b,R,p)-binom.cdf(a-1,R,p)
    plug=np.prod([f(h/m) for h,m in P.values()])
    pred=np.prod([f(rng.beta(h+.5,m-h+.5,20000)).mean() for h,m in P.values()])
    print(R,'min hits rate',round(a/R,5),'plug-in joint',round(plug,3),'predictive joint',round(pred,3),'at .947',round(f(.947)**6,4),'at .945',round(f(.945)**6,4),'uncorrected .9361 pass',f(.9361),'.937',f(.937))
