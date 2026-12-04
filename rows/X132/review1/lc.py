import numpy as np, sys
from scipy.stats import chi2
rng=np.random.default_rng(int(sys.argv[2]))
sb=float(sys.argv[1]); C,m=200,10; n=C*m; reps=int(sys.argv[3])
gh_x,gh_w=np.polynomial.hermite_e.hermegauss(40); gh_w=gh_w/gh_w.sum()
def oracle(lp): return (1/(1+np.exp(-(lp[:,None]+sb*gh_x[None,:])))*gh_w).sum(1)
def groups(s,floor=10,J=10):
    e=np.unique(np.quantile(s,np.linspace(0,1,J+1))[1:-1])
    b=np.searchsorted(e,s,side='left'); _,b=np.unique(b,return_inverse=True); K=b.max()+1
    E1=np.bincount(b,s,K); E0=np.bincount(b,1-s,K); lab=np.empty(K,int); g=0;a1=a0=0
    for k in range(K):
        lab[k]=g; a1+=E1[k]; a0+=E0[k]
        if a1>=floor and a0>=floor: g+=1;a1=a0=0
    if (a1>0 or a0>0) and g>0: lab[lab==g]=g-1
    return lab[b]
cl=np.repeat(np.arange(C),m)
res=dict(notpsd=0,rej=0,rej_diag=0,rej_emp=0,G=0,mineig_rel=[])
for r in range(reps):
    W=rng.normal(size=(n,2)); b=rng.normal(size=C)[cl]*sb
    lp=-1+0.8*W[:,0]+0.8*W[:,1]; A=(rng.random(n)<1/(1+np.exp(-(lp+b)))).astype(float)
    s=oracle(lp); g=groups(s); G=g.max()+1; res['G']+=G
    x=A/s-1; E=np.eye(G)[g]
    Vd=np.diag(np.bincount(g,(1-s)/s,G))
    S=np.zeros((C,G)); np.add.at(S,cl,x[:,None]*E)   # cluster sums per group
    emp=S.T@S
    own=np.diag(np.bincount(g,x**2,G))
    V=Vd+emp-own
    M=x@E
    ev=np.linalg.eigvalsh(V); top=ev.max()
    res['mineig_rel'].append(ev.min()/top)
    if ev.min()<-1e-10*top: res['notpsd']+=1
    else:
        keep=ev>1e-10*top
        evals,evecs=np.linalg.eigh(V); P=evecs[:,evals>1e-10*top]; Wst=((P.T@M)**2/evals[evals>1e-10*top]).sum()
        res['rej']+= chi2.sf(Wst,P.shape[1])<0.05
    res['rej_diag']+= chi2.sf((M**2/np.diag(Vd)).sum(),G)<0.05
    try: res['rej_emp']+= chi2.sf(M@np.linalg.solve(emp,M),G)<0.05
    except np.linalg.LinAlgError: res['rej_emp']+=1
mr=np.array(res['mineig_rel'])
print(f"sb={sb} reps={reps} meanG={res['G']/reps:.2f} notPSD={res['notpsd']/reps:.3f} size_null_form(among PSD)={res['rej']/max(1,reps-res['notpsd']):.3f} size_crossdropped={res['rej_diag']/reps:.3f} size_empirical_sandwich={res['rej_emp']/reps:.3f} median_min_eig_rel={np.median(mr):.3f}")
