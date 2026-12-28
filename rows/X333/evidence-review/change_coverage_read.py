import json,glob,numpy as np
R=[json.loads(l) for f in glob.glob("cov[123]_0.035.jsonl") for l in open(f)]
n0=len(R); R=[r for r in R if not r["other"]]; print("dropped for a whole-sample loss",n0-len(R))
B=R[0]["nf"]; print("fits",len(R),"mean lost share",np.mean([r["lost"]/r["nf"] for r in R]),"other failures",sum(r["other"] for r in R))
G={"all":R,"lost > half":[r for r in R if 2*r["lost"]>B],"lost > 80%":[r for r in R if r["lost"]>.8*B],"lost <= half":[r for r in R if 2*r["lost"]<=B]}
for g,S in G.items():
    if not S: continue
    for n in ("msm[one]","msm[a]","msm[V]"):
        o=[]
        for l in ("surv","all"):
            c=np.array([r[f"{n}|{l}"][0] for r in S]); w=np.mean([r[f"{n}|{l}"][1] for r in S]); o.append(f"{l} {c.mean():.3f} ({np.sqrt(c.mean()*(1-c.mean())/len(c)):.3f}) w {w:.3f}")
        d=np.mean([r[f"{n}|surv"][0]-1.0*r[f"{n}|all"][0] for r in S]); sd=np.std([r[f"{n}|surv"][0]-1.0*r[f"{n}|all"][0] for r in S])/len(S)**.5
        inf=[r for r in S if r[n+"|inf"]=="influence_curve"]
        print(f"{g:13s} n={len(S)} {n:9s}",*o,f"diff {d:.3f} ({sd:.3f})","shown",len(inf), "surv cov shown", round(np.mean([r[f'{n}|surv'][0] for r in inf]),3) if inf else "-", "wald",round(np.mean([r[n+'|wald'] for r in S]),3))
