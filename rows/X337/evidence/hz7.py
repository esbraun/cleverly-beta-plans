"""True hazard, wrong propensity: bias/SE of the two risks, floor .0005 against the event-based rule."""
import sys; from haz import *; import cleverly.longitudinal.hazard as hm
c,n,a,b=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
F=[None]; old=hm.HazardInputs.bounds
hm.HazardInputs.bounds=property(lambda self: old.fget(self) if F[0] is None else (float(np.log(F[0]/(1-F[0]))),float(np.log(.9995/.0005))))
w=np.clip(np.random.default_rng(0).normal(size=2*10**6),-3,3); Tr=[(1-(1-hz(x,w,c))**T).mean() for x in (1,0)]
Z=[[],[]]
for s in range(a,b):
    Y=draw(n,c,s)[[f"Y{t}" for t in range(1,T+1)]].to_numpy(); E_=Y[:,-1].sum(); m=E_/(n+(1-Y[:,:-1]).sum())
    for i,fl in enumerate((None,min(5e-4,m/(np.sqrt(E_)*max(1,np.log(E_)))))): F[0]=fl; Z[i].append(one(n,c,s,.9995,True)[0])
for i,nm in enumerate(("now","log rule")):
    z=np.array(Z[i]); print(c,n,len(z),nm,[f"bias/se {(z[:,2*j].mean()-Tr[j])/z[:,2*j+1].mean():.2f}" for j in (0,1)],"floor",F[0] if i else 5e-4,flush=True)
