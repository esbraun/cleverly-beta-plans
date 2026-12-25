"""One visit, propensity .5, hazard .5, event share .51 in the scored arm; bounded step without a search."""
from common import *
from cleverly.longitudinal import LTMLE
n=2000; a=np.tile([0,1],n//2); i=np.arange(n)//2
d=pd.DataFrame(dict(W=np.arange(n)//2%5,A=a,Y1=(i%100<51).astype(int)))
def run(tag,learner=None,fr=None,regs=None,**kw):
    r=LTMLE(regs or {"t":1},reference="t",horizons=[1],simultaneous=False,random_state=0,n_folds=2,survival_model="hazard",targeting="iterative",outcome_learner=learner or KnownClass(lambda x:np.full(len(x),.5)),treatment_learner=half(),**kw).fit(d if fr is None else fr,outcome=["Y1"],treatment="A",baseline=["W"])
    show(tag,r); f=next(iter(r.fits.values())).hazard; print("     conv",f.converged,"it",f.n_iter,f.failure,"trace",np.round(f.trace[-3:],6)); 
    return r
run("default"); run("bound searched",step_bound=1.)
for m in (1,2,3,20,21): run(f"fixed 1, iter {m}",step_bound=1.,step_search=False,max_iter=m)
run("fixed 1, best",step_bound=1.,step_search=False,iterate="best")
run("fixed .01, 200",step_bound=.01,step_search=False,max_iter=200)
run("fixed .01, 200 scaled",step_bound=.01,step_search=False,max_iter=200,stopping="scaled_var")
