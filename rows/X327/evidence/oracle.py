"""Which side of the binary model check exceeds 5%: the check's covariance, or the estimates. Seven contrasts, n = 1,000."""
import sys,itertools,warnings,json,numpy as np,multiprocessing as mp, check
from cleverly.longitudinal import structural as S
G=[]
_o=S.StructuralNestedMeanResult.check_model
def spy(self,*a,**k):
    r=_o(self,*a,**k); G.append((r.structural-r.nonparametric,r.covariance,r.pvalue)); return r
S.StructuralNestedMeanResult.check_model=spy
def f(a): G.clear(); check.one(a); return G[0] if G else None
if __name__=='__main__':
    from scipy.stats import chi2
    c=dict(T=3,n=1000,kind='bin',folds=int(sys.argv[1]))
    with mp.Pool(2) as p: g=[x for x in p.map(f,[('bin3_n1000',c,r) for r in range(int(sys.argv[2]))]) if x]
    g=[x for x in g if np.isfinite(x[2])]; D=np.array([x[0] for x in g]); V=np.array([x[1] for x in g]); O=np.cov(D.T); m=D.mean(0)
    w=np.einsum('ip,pq,iq->i',D,np.linalg.inv(O),D); L=np.linalg.cholesky(np.linalg.inv(O)); ev=np.linalg.eigvalsh(L.T@V.mean(0)@L)
    print('folds',sys.argv[1],'fits',len(g),'shipped',np.mean([x[2]<.05 for x in g]),'true covariance, chi-square',np.mean(chi2.sf(w,7)<.05),'mean/SD',np.round(m/np.sqrt(np.diag(O)),2).tolist(),'eigenvalues of mean covariance over the true one',np.round(ev,2).tolist())
