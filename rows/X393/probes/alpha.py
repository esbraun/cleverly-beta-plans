"""Exploratory, not declared. A fixed alpha=.99 floors a risk near .01, as a node bound would. Usage: alpha.py samples"""
import os
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[k]='1'
import sys,warnings
from small import *
from multiprocessing import Pool
from scipy.integrate import quad
def one(t):
    b,s=t; warnings.filterwarnings('ignore'); J,m=20,48; n=J*m; r=np.random.default_rng(s)
    W=r.normal(size=n); A=r.binomial(1,.5,n); p=expit(b+.5*W+.5*A)
    d=pd.DataFrame(dict(g=np.repeat(np.arange(J),m),W=W,A=A,Y=r.binomial(1,p),wt=1.))
    F=lambda **o:go(TMLE,CausalData.from_frame(d,outcome='Y',treatment='A',covariates=['W'],weights='wt',replicates=jk(d,J)),outcome_learner=LR(),treatment_learner=LR(),cross_fit=False,estimands=('ey1','ey0','ate'),replicate_variance='refit',**o)
    try: return b,F(alpha=.99),F()
    except Exception as e: return b,repr(e)[:150],None
if __name__=='__main__':
    B=(-4.5,-4.); I=lambda c:quad(lambda w:np.exp(-w*w/2)/np.sqrt(2*np.pi)*expit(c+.5*w),-12,12)[0]
    with Pool(4) as P: R=P.map(one,[(b,70000+i) for b in B for i in range(int(sys.argv[1]))],chunksize=5)
    E=[r for r in R if r[2] is None]; print('errors',len(E),E[:1])
    for b in B:
        T=dict(ey1=I(b+.5),ey0=I(b)); T['ate']=T['ey1']-T['ey0']
        for k in T:
            for name,sel in(('clean',lambda x:not x['open'] and not x['full'][0]),('silent',lambda x:x['open'] and not x['full'][0]),('full open',lambda x:x['full'][0])):
                g=[(x['est'][k],y['est'][k]) for c,x,y in R if y and c==b and sel(x) and x['est'][k][1] and y['est'][k][1]]
                if g: print(b,k,'truth %.4f'%T[k],name,len(g),'cover %.3f default %.3f'%tuple(np.mean([z[i][2][0]<=T[k]<=z[i][2][1] for z in g]) for i in(0,1)),'median SE ratio %.2f'%np.median([z[0][1]/z[1][1] for z in g]))
