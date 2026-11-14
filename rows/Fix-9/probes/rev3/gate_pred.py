"""Review 3, finding 5: ic_gap clause pass probabilities, plug-in and with the lognormal parameters drawn
from their posterior (predictive).  Adapted from probes/review3/gate.py; also prints the predictive family."""
import json, numpy as np
from scipy import stats
P="/tmp/claude-0/fix9-plan/"
rows=[json.loads(l) for f in ("ictm_r3n.jsonl","ictmb_n.jsonl") for l in open(P+f)]
B2={"G":.10,"C":.10,"T":.05,"B":.04,"U":.04,"S":.10}; B20={"G":.10,"C":.10,"T":.04,"B":.03,"U":.03,"S":.10}
modes=set((r["law"],r["mode"]) for r in rows); print(sorted(modes))
rng=np.random.default_rng(1)
fam=1
famp=1
for law in "GTCSBU":
    mode="r3" if law in "GTCS" else "r3s"
    g2=np.array([r["gap"] for r in rows if r["law"]==law and r["mode"]==mode and r["n"]==2000])
    g20=np.array([r["gap"] for r in rows if r["law"]==law and r["mode"]==mode and r["n"]==20000])
    mu,sd=np.log(g20).mean(),np.log(g20).std(ddof=1)
    p1=stats.norm.cdf((np.log(B20[law])-mu)/sd); each=p1**30
    # bootstrap fall and b2000
    m2=np.array([np.median(rng.choice(g2,80)) for _ in range(20000)]); m20=np.array([np.median(rng.choice(g20,30)) for _ in range(20000)])
    fall=(m20<=0.6*m2).mean(); b2=(m2<=B2[law]).mean()
    # parametric-uncertainty: posterior predictive with t for mu, chi2 for sd
    k=len(g20); sims=[]
    for _ in range(20000):
        s2=(k-1)*sd**2/rng.chisquare(k-1); m=rng.normal(mu,np.sqrt(s2/k))
        sims.append(stats.norm.cdf((np.log(B20[law])-m)/np.sqrt(s2))**30)
    print(law,"n2k=%d n20k=%d med2k %.4f med20k %.4f max20k %.4f | fall %.4f b2000 %.4f each20k(plug-in lognormal) %.4f  each20k(predictive) %.4f"%(len(g2),len(g20),np.median(g2),np.median(g20),g20.max(),fall,b2,each,np.mean(sims)))
    if law!="S": fam*=fall*b2*each; famp*=fall*b2*np.mean(sims)
print("family product over gated laws (plug-in):",round(fam,4))
print("family product over gated laws (predictive):",round(famp,4))
