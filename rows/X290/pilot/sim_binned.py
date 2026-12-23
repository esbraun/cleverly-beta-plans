"""Pilot 2: the near-floor arm as DoseResponseTMLE computes it (true Q, true hazard on the fit's own bins)."""
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import numpy as np
from multiprocessing import Pool
from scipy.stats import norm,t as T
from cleverly.dose_response import equivalent_kernel as ek,target_pair,pair_name,DoseResponse
from cleverly.inference import make_estimate
from cleverly.learners.density import bin_edges,default_density_bins
from tests.studies import dose_response_law as L
S=(0.,5.); z=norm.ppf(.975); GL=np.polynomial.legendre.leggauss(24)
NEAR=((1.,.1),(1.,4.9),(.5,.25),(.5,4.75))
CELLS={'binary':(2000,NEAR,False,None),'gauss':(2000,NEAR,True,None),'strataV1':(8000,((1.,.25),),False,1)}
def nodes(h,x):
    e=np.linspace(max(S[0],x-h),min(S[1],x+h),3)
    t=np.concatenate([(b-a)/2*GL[0]+(a+b)/2 for a,b in zip(e,e[1:])]); w=np.concatenate([(b-a)/2*GL[1] for a,b in zip(e,e[1:])])
    k=ek(t,x,h,S); return t,k,w*k
def one(cell,seed):
    n,pairs,g,v=CELLS[cell]; d=L.sample(n,seed,gaussian=g); W=d[['W1','W2','W3']].to_numpy(); a=d['A'].to_numpy(); y=d['Y'].to_numpy(dtype=float)
    e=bin_edges(a,default_density_bins(n)); m=L.dose_mean(W); b=np.clip(np.searchsorted(e,a,side='right')-1,0,len(e)-2)
    lo=np.where(b==0,-np.inf,e[b]); hi=np.where(b==len(e)-2,np.inf,e[b+1])
    go=(norm.cdf((hi-m)/L.SIGMA)-norm.cdf((lo-m)/L.SIGMA))/(e[b+1]-e[b])
    om=np.ones(n) if v is None else ((W[:,0]>0)==bool(v))*1.
    r,s=(-15.,30.) if g else (0.,1.)
    u=W@np.array(L.U_LOADINGS); out=[]
    q=lambda x:(L.q_bar(x,W,gaussian=g)-r)/s
    qo=q(a)
    for h,x in pairs:
        t,k,pw=nodes(h,x); N=np.column_stack([q(np.full(n,c)) for c in t]); wo=ek(a,x,h,S)
        p=target_pair((y-r)/s,qo,N,wo/go,wo,k,pw,om,fluctuation='linear' if g else 'logistic')
        ic=getattr(p,'influence_curve',None); ic=p.curve if ic is None else ic
        E=make_estimate('x',r+s*p.psi,ic*s,n=n,rule_widened=False,outcome_family='gaussian')
        out.append((E.psi,E.std_error,E.effective_df,E.acceleration,*E.ci))
    return out
def run(a): return [one(a[0],s) for s in range(a[1],a[1]+a[2])]
def check():
    from cleverly.estimators import DoseResponseTMLE
    sys.path.insert(0,'/home/user/plans/external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance')
    import law as A
    n,_,_,_=CELLS['binary']
    for seed in range(9_800_000,9_800_004):
        d=L.sample(n,seed); f=DoseResponseTMLE(DoseResponse(doses=(.1,.25,4.75,4.9),bandwidths=(.5,1.),support=S),outcome_learner=A.ContrastQ(),treatment_learner=A.ContrastHazard(edges=bin_edges(d['A'].to_numpy(),default_density_bins(n))),random_state=0).fit(d,outcome='Y',treatment='A',covariates=['W1','W2','W3'])
        print('check',seed,[('%.1e'%abs(f.estimate(h,x).psi-o[0]),'%.1e'%abs(f.estimate(h,x).std_error/o[1]-1)) for (h,x),o in zip(NEAR,one('binary',seed))],flush=True)
if __name__=='__main__':
    import warnings; warnings.simplefilter('ignore')
    if sys.argv[1]=='check': check(); sys.exit()
    c,M=sys.argv[1],int(sys.argv[2])
    with Pool(4) as p: r=np.array([x for y in p.imap(run,[(c,int(sys.argv[3])+i,50) for i in range(0,M,50)]) for x in y])
    n,pairs,g,v=CELLS[c]
    for j,(h,x) in enumerate(pairs):
        tr=L.smoothed(h,x,gaussian=g,stratum=v); p,s,df,ac,lo,hi=r[:,j].T; f=lambda l,u:f"{int(((l<=tr)&(tr<=u)).sum())}/{M}={((l<=tr)&(tr<=u)).mean():.4f} low {(u<tr).mean():.4f} high {(l>tr).mean():.4f}"
        print(c,(h,x),f'T={tr:.3f} se_ratio={s.mean()/p.std():.3f} df median {np.median(df):.0f} q95 {np.quantile(df,.95):.0f} accel {ac.mean():+.3f} | wald {f(p-z*s,p+z*s)} | skewt {f(lo,hi)}',flush=True)
