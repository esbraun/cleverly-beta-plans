"""Exercise the projected frame through public policy fit, refits and storage."""
import warnings
from check import sample, LogisticRegression, np
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
from cleverly.interventions import Shift

def run(d,opts):
    lr = LogisticRegression(max_iter=500)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        r = TMLE(policies=[Shift(0.,cap=None),Shift(.2,cap=4.)],ratio='density',
                 density_bins=6,outcome_learner=lr,treatment_learner=lr,
                 simultaneous=False,random_state=42199173,**opts).fit(
                     d,outcome='Y',treatment='A',covariates=['W'],
                     weights='wt',id='unit').single()
    def values(z):
        return [(k,x.psi,x.plugin_std_error,x.plugin_interval,x.inference,
                 x.support.label,x.influence_curve.tobytes(),repr(x.bootstrap))
                for k,x in z.estimates.items()]
    out = values(r)
    assert out == values(loads(dumps(r)))
    return out,[(w.category.__name__,str(w.message)) for w in ws]

d,e = sample(22)
for f in (d,e):
    f['unit'] = np.arange(len(f))//2
for opts in [dict(cross_fit=False,n_bootstrap=4),dict(n_folds=5,repeats=3)]:
    a,w = run(d,opts)
    b,v = run(e.loc[e.wt>0].reset_index(drop=True),opts)
    assert (a,w)==(b,v)
    print(opts,len(a),a[-1][:5],len(w))

from cleverly.learners.crossfit import Folds
from cleverly.learners.density import fit_conditional_density, bin_edges
def hazard(a,weights,mask,edges):
    return fit_conditional_density(LogisticRegression(max_iter=500),a[:,None]**2,a,
        weights,Folds(assignment=np.arange(len(a))%5,n_folds=5),
        edges=edges,fit_mask=mask)[0]

a = np.r_[np.linspace(-2,-1,500),np.linspace(1,2,500),0.]
w = np.ones(len(a))
w[-1] = 0.
for edges in (None,[-3.,-.5,.5,3.]):
    x = hazard(a[:-1],w[:-1],None,edges)
    y = hazard(a,w,w>0,edges)
    b = hazard(a,w,None,edges)
    assert np.array_equal(x.edges,y.edges) and np.array_equal(x.occupied,y.occupied)
    gap = np.max(abs(x.bin_probabilities-y.bin_probabilities[:-1]))
    assert gap < 1e-12
    print('bins',b.n_bins,x.n_bins,'empty',sum(~b.occupied),sum(~x.occupied),'gap',gap)
