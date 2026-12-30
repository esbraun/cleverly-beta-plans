import pickle,glob,sys,numpy as np
n={0:"k2_l2_none_survival 11",1:"k3_l2_censored_survival 30"}
for i in n:
    o=[r for f in glob.glob(f"/tmp/r/out/x{i}-*") for r in pickle.load(open(f,"rb")) if len(r)>2]
    if not o: continue
    psi=np.array([r[1] for r in o]); s=np.array([r[2] for r in o]); se=np.array([r[6] for r in o]); print(n[i],"fits",len(o),"active",np.mean([r[7]<1 for r in o]).round(3))
    for k,l in ((0,"main"),(1,"first"),(2,"guard")): print("  ",l,"mean SE/SD",[round(se[s[:,j],k,j].mean()/psi[s[:,j],j].std(ddof=1),3) for j in range(s.shape[1])])
