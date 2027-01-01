"""Run with each source tree and compare stdout."""
import hashlib,warnings
import numpy as np
from tests.unit import test_mtp_atoms as a, test_vector_density_route as v
from cleverly.interventions import policy
from cleverly.learners import Folds
from cleverly.learners.density import fit_conditional_density
from cleverly.learners.pooled_hazard import PooledHazardLogistic
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from check import sample
def digest(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()
def compare(label,fn):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        z=fn()
    print(label,digest([(k,x.psi,x.plugin_std_error,x.plugin_interval,x.inference,x.support.label,x.influence_curve.tobytes()) for k,x in z.estimates.items()]),digest([(w.category.__name__,str(w.message)) for w in ws]))
d,e=sample(48)
lr=LogisticRegression(max_iter=1000)
for f in (d,e):
    compare('classifier'+str(len(f)),lambda: TMLE(policies=[a.Shift(.2,cap=4.)],ratio='classifier',outcome_learner=lr,treatment_learner=lr,cross_fit=False,random_state=42199173).fit(f,outcome='Y',treatment='A',covariates=['W'],weights='wt').single())
with __import__('unittest.mock',fromlist=['patch']).patch.object(policy,'_ATOM_CHECK',False):
    compare('mixed point',lambda:a._point_fit("density"))
    for engine in (a.LTMLE,a.SDR):
        compare(engine.__name__,lambda:a._panel_fit(engine,"density"))
    compare('joint point',v.fit_point)
    compare('joint longitudinal',v.fit_long)
for learner in (lr, LogisticRegression(solver='liblinear',random_state=5),PooledHazardLogistic()):
    g=np.arange(len(d))//2
    z,_=fit_conditional_density(learner,d[['W']].to_numpy(),d.A.to_numpy(),np.linspace(.5,2,len(d)),Folds(g%5,5),groups=g,n_bins=40)
    print(type(learner).__name__,digest((z.edges.tobytes(),z.occupied.tobytes(),z.bin_probabilities.tobytes())))
