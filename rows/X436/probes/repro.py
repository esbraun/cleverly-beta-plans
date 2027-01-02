import warnings
from types import SimpleNamespace
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.longitudinal import LTMLE, SDR
from cleverly.validation.longitudinal import _longitudinal_stagewise
from cleverly.validation._sampled_refute import check_sample
from tests.longitudinal_mtp import MIXED_COLUMNS, mixed_regimens

seed = 74360129
def fit(k=0, mixed=False, cluster=False, known=False, engine=LTMLE, s=seed, n=480, q=.94, ordinary=False):
    rng = np.random.default_rng(s)
    w, d, e = rng.normal(size=(3,n))
    a,b,y = (rng.random((3,n)) < .5).astype(int)
    f = pd.DataFrame(dict(W=w,D1=d,D2=e,F1=a,F2=b,Y=y,L2=rng.normal(size=n),wt=1,p=.5,r=.5))
    if k:
        t = f.iloc[:k].copy()
        if not mixed and not ordinary:
            t = t.assign(W=(-200. if engine is SDR else 200.),F1=1,F2=1,Y=1,p=.001,r=.999)
        f = pd.concat([f,t.assign(wt=0)],ignore_index=True)
    f['cl'] = f.index//4
    lr = LogisticRegression(C=np.inf,solver='newton-cholesky',tol=1e-11)
    if ordinary and mixed: lr = LogisticRegression(max_iter=500)
    kw = dict(n_folds=1,random_state=s,simultaneous=False,g_bounds=(.01,1.),
              outcome_learner=lr,pseudo_learner=LinearRegression(),treatment_learner=lr)
    cols = dict(outcome='Y',baseline=['W'],time_varying=[[],[]],treatment=['F1','F2'])
    plans = {'yes':1,'no':0}
    if mixed:
        cols = MIXED_COLUMNS.copy()
        plans = mixed_regimens(('natural',))
        kw.update(ratio='density',ratio_trim=q)
    if known:
        cols.update(mechanism_law='target',treatment_probabilities={'F1':{0:'r',1:'p'},'F2':{0:'r',1:'p'}})
    with warnings.catch_warnings(record=True) as msgs:
        z = engine(plans,**kw).fit(f,weights='wt',id='cl' if cluster else None,**cols)
    x = next(iter(z.estimates.values()))
    print(s,k,x,x.psi,x.plugin_std_error,x.inference,[m.category.__name__ for m in msgs])
    if mixed:
        tr = z.fits['natural'].ratio_trim
        print(tr.trimmed_share,np.unique(tr.entries[:n],return_counts=True))
    elif not known and not cluster:
        print(_longitudinal_stagewise(z).rows[0])
    return z

def sample():
    for v in ([[0,0],[1,1],[1,0],[2,1]],[[0,0],[1,1],[1,0],[0,1]]):
        d = SimpleNamespace(treatment_kind='vector',treatment_components=v,
            component_levels=((0,1,2),(0,1)),weights=np.array([1,1,1,int(v[-1][0]==0)]))
        try:
            print('sample',check_sample(d,np.arange(3)))
        except ValueError as err:
            print(err)

if __name__=='__main__':
    from cleverly.exceptions import CapabilityError
    for opts in [dict(mixed=True),{},dict(cluster=True),dict(cluster=True,mixed=True,q=.85),dict(known=True),dict(engine=SDR)]:
        for k in (0,80):
            try: fit(k,**opts)
            except CapabilityError as e:
                if not (k and opts.get('known')): raise
                print(e)
    sample()
