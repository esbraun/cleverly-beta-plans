"""Own inputs, full fits on main f692d5fe. What today reports, and what each rule would do."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from base import *
from screen import block
def pooled(w,tests,mask=None):
    w=np.asarray(w,float)*(1 if mask is None else mask); m=min((w[j]>0).sum() for j in tests); V=len(tests)
    if m<2: return False
    q=w[w>0]/w[w>0].mean(); c=(q**2).mean()-1
    return bool((1-2*q.max()/m+(1+c)/m)>=.8649*(1+V*c/m))
r=np.random.default_rng(7); N=1000
x=r.normal(size=N); a=r.integers(2,size=N); y=5+x+a+r.normal(size=N)
def show(tag,z,t,mask=None,**k):
    v=k.pop('n_folds',5)
    try:
        b=fit(z,estimands=t,n_folds=v,cv_evaluation=True,q_bounds=k.pop('q_bounds',(-20.,30.)),**k).single()
    except Exception as e: print(tag,type(e).__name__,str(e)[:150]); return
    J=[j for _,j in random_partition(len(z),v,seed=0)]
    for q,e in b.estimates.items():
        s=b.cv_targeting.pooled[q]; M=(z.a==1).to_numpy() if q=='att' else None
        ww=z.w*(1 if M is None else M)
        print(tag,q,round(e.psi,3),ci(e),'stacked',ci(s),e.inference,'| plan shows',block(ww,J)[2],'pooled shows',pooled(z.w,J,M))
def ci(q):
    try: return np.round(q.ci,3)
    except Exception: return 'withheld'
D=lambda **k: pd.DataFrame(dict(x=x,a=a,y=y,w=1.)|k)

w=np.ones(N);w[:500]=0; show('half weight 0',D(w=w),('ate','att'))
w=np.ones(N);w[0]=1e-6; show('one weight 1e-6',D(w=w),('ate','att'))
w=np.ones(N);w[0]=0; show('that weight 0',D(w=w),('ate','att'))
w=1/r.uniform(.2,1,N); show('sampling weights 1 to 5',D(w=w),('ate','att'))
show('one-value outcome',D(y=5.),('ey_obs','ate'))
show('changed unit x1000',D(y=y*1000),('ate',),q_bounds=(-20000.,30000.))
ar=(r.random(N)<.08).astype(int); show('8% treated',D(a=ar,y=5+x+ar+r.normal(size=N)),('ate','att'))
ar=(r.random(N)<.08).astype(int); show('8% treated, V=10',D(a=ar,y=5+x+ar+r.normal(size=N)),('ate','att'),n_folds=10)
