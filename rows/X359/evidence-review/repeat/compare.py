import sys,warnings
warnings.simplefilter('ignore')
sys.path.extend(['plans/rows/X359/evidence','plans/rows/X359/evidence-check'])
from form import *
import addform as ref,measure as m
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer
from sklearn.linear_model import LinearRegression
rng=np.random.default_rng(359)
for law in ['two','trial','strata','score','strong']:
    f,_=m.draw(law,'binary',1000,rng)
    res=m.fit(f,'binary',law,guard=())
    nu=res.nuisance; q=np.column_stack([nu.outcome.arms[k] for k in (0,1)])
    a=f.A.to_numpy(int);y=f.Y.to_numpy();g=f[['p0','p1']].to_numpy()
    x=np.c_[np.ones(len(f)),f[m.MOD(law)]]
    b,r,d,u,c,Q=fit(x,a,y,g,q,np.ones(len(a)),degree=3)
    cp=ref.Cof(a,y,Q.T,x,g.T,'cubic','n')
    print(law,'ordinary',abs(b-[e.psi for e in res.estimates.values()]).max(),'C',abs(cp-c).max(),'mean',abs(u.mean(0)).max(),flush=True)
    if law=='two':
        for red in [m.reduced('linear'),m.reduced('cubic'),dict(m.reduced('linear'),reduced_outcome_learner=make_pipeline(SplineTransformer(n_knots=5),LinearRegression()))]:
            e=list(m.fit(f,'binary',law,**red).estimates.values())
            b,r,d,u,*_=fit(x,a,y,g,q,np.ones(len(a)),degree=1 if type(red['reduced_outcome_learner'])==LinearRegression else 3)
            print(type(red['reduced_outcome_learner']).__name__,e[0].support.label,e[0].inference,'shipped SE',np.round([z.plugin_std_error for z in e],5),'new linear/cubic',np.round(u.std(0)/np.sqrt(len(f)),5),flush=True)
