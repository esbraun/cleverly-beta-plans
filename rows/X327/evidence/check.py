"""Size of check_model with several contrasts: exact-null law, binary nodes, gaussian Y, dense or thin."""
import os; os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
import zlib,sys,json,warnings,time,itertools,numpy as np,pandas as pd,multiprocessing as mp
from scipy.stats import chi2
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
from cleverly.exceptions import CleverlyError
if __name__=="__main__": cells=json.load(open(sys.argv[1])); R=int(sys.argv[2])
def one(a):
    name,c,r=a; warnings.simplefilter('ignore'); rng=np.random.default_rng([3273,zlib.crc32(name.encode()),r])
    T,n=c['T'],c['n']; ex=lambda x:1/(1+np.exp(-x))
    w=rng.normal(size=n); J=c.get('J'); cid=np.repeat(np.arange(J),n//J) if J else None
    if J: w=.7*rng.normal(size=J)[cid]+.7*w
    f={'W':w}; A=[];L=[]; y=.5*w
    for t in range(T):
        l=.4*w+(.4*A[-1] if A else 0)+rng.normal(size=n); L.append(l); f[f'L{t+1}']=l
        lo=c.get('slope',.5)*l+(c.get('shift',0) if t==T-1 else 0); at=(rng.random(n)<ex(lo))*1.; A.append(at); f[f'A{t+1}']=at
        y=y+.4*l+.5*at
    y=y+rng.normal(size=n)
    if J: y=y+.5*rng.normal(size=J)[cid]
    if c.get('kind')=='bin':
        # additive probabilities on a bounded scale
        L=[(rng.random(n)<.5)*1. for _ in range(T)]; y=.25+0*w; 
        for t in range(T):
            f[f'L{t+1}']=L[t]; at=(rng.random(n)<ex(L[t]-.5+(c.get('shift',0) if t==T-1 else 0)))*1.; A[t]=at; f[f'A{t+1}']=at; y=y+.08*L[t]+.08*at
        y=(rng.random(n)<y)*1.
    f['Y']=y; f=pd.DataFrame(f)
    for t in range(T): f[f'A{t+1}']=f[f'A{t+1}'].astype(int)
    if J: f['id']=cid
    regs={''.join(map(str,g)):list(g) for g in list(itertools.product((0,1),repeat=T))[:c.get('q',99)+1]}
    fam='binomial' if c.get('kind')=='bin' else 'gaussian'
    m=StructuralNestedMean(regs,reference='0'*T,blip_features={t+1:[] for t in range(T)},n_folds=c.get('folds',1),random_state=r,simultaneous=False,outcome_learner=GLM(family=fam),treatment_learner=GLM(family='binomial'))
    try:
        res=m.fit(f,outcome='Y',treatment=[f'A{t+1}' for t in range(T)],baseline=['W'],time_varying=[[f'L{t+1}'] for t in range(T)],family=fam,**({'id':'id'} if J else {}))
        k=res.check_model(q_bounds=(float(y.min())-1,float(y.max())+1)) if fam=='gaussian' else res.check_model()
    except CleverlyError as e: return name,str(e)[:90]
    return name,(k.statistic,k.df,k.pvalue,k.reference_df,k.reason or '')
if __name__=='__main__':
    t=time.time(); got={}
    with mp.Pool(4) as p:
        for name,o in p.imap_unordered(one,[(n,c,r) for n,c in cells.items() for r in range(R)],chunksize=5): got.setdefault(name,[]).append(o)
    print('sec',round(time.time()-t))
    for name in cells:
        g=got[name]; ok=[o for o in g if not isinstance(o,str) and np.isfinite(o[2])]; no=[o for o in g if isinstance(o,str) or not np.isfinite(o[2])]
        if not ok: print(name,'none',no[0]); continue
        s=np.array([o[0] for o in ok]);p=np.array([o[2] for o in ok]);q=ok[0][1]
        print(f"{name:14} q {q} kept {len(ok)} none {len(no)} | hotelling .05 {np.mean(p<.05):.3f} .01 {np.mean(p<.01):.3f} | chi2 .05 {np.mean(chi2.sf(s,q)<.05):.3f} | nu {np.median([o[3] for o in ok]):.1f}", str(no[0])[:140] if no else '')
