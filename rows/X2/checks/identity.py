import numpy as np, itertools
from scipy.linalg import hadamard
rng=np.random.default_rng(3)
L=4; psu=np.repeat(np.arange(2*L),5); strat=psu//2; n=psu.size
w=rng.uniform(0.5,3,n); D=rng.normal(size=n)+strat  # non-zero stratum means
psi=np.sum(w*D)/w.sum(); wt=n*w/w.sum(); IC=wt*(D-psi)
def var(mult,scale,rscale,mse=True):
    t=mult.T@IC/n; t0=IC.sum()/n
    pos=rscale>0; c=t0 if mse else t[pos].mean()
    return scale*np.sum(rscale*(t-c)**2)
T=np.bincount(psu,IC); karim_u=np.bincount(psu,w*(D-psi)); N=w.sum()
karim=sum(2*np.var(karim_u[2*h:2*h+2],ddof=1)*... if False else 0 for h in [])
karim=sum(2/(2-1)*np.sum((karim_u[2*h:2*h+2]-karim_u[2*h:2*h+2].mean())**2) for h in range(L))/N**2
H=hadamard(8)[:, 1:L+1]; R=8
def half(rho):
    M=np.empty((n,R))
    for r in range(R):
        for h in range(L):
            s=H[r,h]; M[psu==2*h,r]=1+s*(1-rho); M[psu==2*h+1,r]=1-s*(1-rho)
    return M
out={}
out['karim']=karim
out['BRR']=var(half(0),1/R,np.ones(R)); out['BRR_mean']=var(half(0),1/R,np.ones(R),False)
out['Fay.5']=var(half(.5),1/(R*.25),np.ones(R)); out['Fay_as_BRR']=var(half(.5),1/R,np.ones(R))
Mj=np.ones((n,2*L))
for k in range(2*L):
    h=k//2; Mj[strat==h,k]=2.0; Mj[psu==k,k]=0.0
out['JKn']=var(Mj,1,np.full(2*L,.5)); out['JKn_mean']=var(Mj,1,np.full(2*L,.5),False)
out['JKn_no_rscale']=var(Mj,1,np.ones(2*L))
# bootstrap enumerated all 2^L half-samples, m_h=1
pats=list(itertools.product([1,-1],repeat=L)); Rb=len(pats); Mb=np.empty((n,Rb))
for r,p in enumerate(pats):
    for h in range(L): Mb[psu==2*h,r]=1+p[h]; Mb[psu==2*h+1,r]=1-p[h]
out['boot_mse/karim']=var(Mb,1/(Rb-1),np.ones(Rb))/karim
# JK1 on J=8 PSUs vs cluster IC variance
J=2*L; M1=np.full((n,J),J/(J-1))
for k in range(J): M1[psu==k,k]=0
S=np.bincount(psu,IC)
out['JK1']=var(M1,(J-1)/J,np.ones(J)); out['clusterIC']=J*np.var(S,ddof=1)/n**2
# uncentred curve: add constant to D -> BRR changes?
IC2=IC+wt*0.7; t=half(0).T@IC2/n; out['BRR_shiftedD']=np.sum((t-IC2.sum()/n)**2)/R
for k,v in out.items(): print(f'{k:16s} {v:.12g}')
