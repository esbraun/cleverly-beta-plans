import json,sys,numpy as np
rows=[]
for f in sys.argv[1:]:
    for l in open(f):
        if l.startswith("{"): rows.append(json.loads(l))
Tb=0.26127; 
for l in open(sys.argv[1]):
    if l.startswith("truths"): T,Tb=map(float,l.split()[1:])
r={k:np.array([x[k] for x in rows]) for k in rows[0]}
n=len(rows); print("n draws",n,"truths",T,Tb)
ra=r["se_force"]/r["se_alone"]; rc=r["se_co"]/r["se_alone"]; rd=r["se_def"]/r["se_alone"]
print("force/alone: min %.3f median %.3f; share>=0.9 %.2f"%(ra.min(),np.median(ra),(ra>=0.9).mean()))
print("controls/alone: min %.3f median %.3f; share>=0.9 %.2f"%(rc.min(),np.median(rc),(rc>=0.9).mean()))
print("default/alone: min %.3f median %.3f max %.3f; share<0.8 %.2f"%(rd.min(),np.median(rd),rd.max(),(rd<0.8).mean()))
print("default below force and controls: %.2f"%((r["se_def"]<np.minimum(r["se_force"],r["se_co"])).mean()))
e=r["b_psi"]-Tb
print("binary: mean err %.4f (mc se %.4f), mean se %.4f, sd est %.4f, bias/sd %.2f, cover %d/%d"%(e.mean(),e.std(ddof=1)/np.sqrt(n),r["b_se"].mean(),r["b_psi"].std(ddof=1),e.mean()/r["b_psi"].std(ddof=1),((r["b_lo"]<=Tb)&(Tb<=r["b_hi"])).sum(),n))
print("controls cover %d/%d force cover %d/%d"%(r["co_cov"].sum(),n,r["fa_cov"].sum(),n))
s11=[x for x in rows if x["seed"]==11]; print("seed 11:",s11)
