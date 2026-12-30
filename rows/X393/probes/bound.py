"""See declared-bound.md. Usage: bound.py run out samples | bound.py read out"""
import sys,json,os
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[k]='1'
import warnings
from small import *
from multiprocessing import Pool
K='ey_regimen[one]'
def one(t):
    J,p,s=t; warnings.filterwarnings('ignore')
    n=12*J; r=np.random.default_rng(s); a=np.arange(n)%2
    h=LongitudinalData.from_frame(pd.DataFrame(dict(g=np.arange(n)//12,w=r.normal(size=n),a=a,y=r.binomial(1,np.where(a,p,.32)))),baseline=['w'],treatment=['a'],outcome='y',id='g')
    L=lambda **o:go(LTMLE,h,regimens={'zero':[0],'one':[1]},n_folds=1,outcome_learner=LinearRegression(),treatment_learner=LR(),cluster_variance='jackknife',**o)
    try: b=L(node_bounds={1:(.03,1.)}); d=L()
    except Exception as e: return dict(J=J,p=p,seed=s,error=repr(e)[:90])
    return dict(J=J,p=p,seed=s,full=b['full'][0],open=b['open'],b=b['est'],d=d['est'])
def read(f):
    R=[json.loads(l) for l in open(f)]; print('fits',len(R),'errors',sum('error' in r for r in R)); R=[r for r in R if 'b' in r]
    for J in(8,20):
        for k in(K,'ate_regimen[one vs zero]'):
            for p in(.05,.08,.10,.15):
                t=p if k==K else p-.32
                for name,sel in(('all',lambda r:1),('clean',lambda r:not r['open'] and not r['full']),('silent',lambda r:r['open'] and not r['full']),('full open',lambda r:r['full'])):
                    g=[(r['b'][k],r['d'][k]) for r in R if r['J']==J and r['p']==p and sel(r) and r['b'][k][1] is not None and r['d'][k][1] is not None]
                    if not g: continue
                    c=lambda i:np.mean([x[i][2][0]<=t<=x[i][2][1] for x in g])
                    print(f'{J:3d} {k[:14]:14s} {p:.2f} {name:9s} {len(g):4d} cover {c(0):.3f} unbounded {c(1):.3f} median SE ratio {np.median([x[0][1]/max(x[1][1],1e-12) for x in g]):.2f} max est diff {max(abs(x[0][0]-x[1][0]) for x in g):.4f}')
if __name__=='__main__':
    if sys.argv[1]=='read': read(sys.argv[2])
    else:
        with Pool(4) as P,open(sys.argv[2],'w') as f:
            for r in P.imap_unordered(one,[(J,p,60000+i) for J in(8,20) for p in(.05,.08,.10,.15) for i in range(int(sys.argv[3]))],chunksize=5): print(json.dumps(r),file=f)
