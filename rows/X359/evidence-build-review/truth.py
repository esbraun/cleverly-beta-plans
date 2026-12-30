import sys,numpy as np,glob; from scipy.special import expit
def truth(law):
    r=np.random.default_rng(1); n=4_000_000; v,w=r.normal(size=(2,n)); 
    if law=="strata": v=v+r.integers(0,3,n)
    m=lambda a:expit(-.3+.4*a*(1+v)+.8*v*w+.5*w); X=np.column_stack([np.ones(n),v,w]); return np.linalg.lstsq(X.T@X,X.T@(m(1)-m(0)),rcond=None)[0]
for key in sorted({tuple(p.split("rmse-")[1].split("-")[:3]) for p in glob.glob("/home/user/runs/rev/rmse-*.npy")}):
    tag,law,n=key; R=np.concatenate([np.load(p) for p in sorted(glob.glob(f"/home/user/runs/rev/rmse-{tag}-{law}-{n}-*.npy"))]); b=truth(law); out=[]
    s0=R[:,16:19].std(0)
    for i,nm in enumerate(["both","Q","none"]):
        B=R[:,8*i:8*i+3]; c=R[:,8*i+6]; e=(B-b); out.append(f"{nm}: bias/sd0 {np.round(e.mean(0)/s0,2)} rmse/sd0 {np.round(np.sqrt((e**2).mean(0))/s0,2)} conv {c.mean():.2f} median max move of g {np.median(R[:,8*i+7]):.2f}")
        if i==0 and 0<c.mean()<1: out[-1]+=f" | rmse/sd0 converged {np.round(np.sqrt((e[c==1]**2).mean(0))/s0,2)} not {np.round(np.sqrt((e[c==0]**2).mean(0))/s0,2)}"
    print(tag,law,n,len(R),"draws\n   "+"\n   ".join(out))
