"""Exercise missing outcomes, clusters, scale, counts, saved steps and replay."""
import os,sys,pickle,warnings
from pathlib import Path
import numpy as np, pytest, cleverly
from cleverly.longitudinal import LTMLE,SDR
from cleverly.longitudinal.estimator import longitudinal_truncation_curve
from cleverly.longitudinal.sequential import constant_nodes
from tests.unit import test_bootstrap_fast_path as boot
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/'src')
sys.path.insert(0,os.environ['PROBES'])
import trial as t
warnings.simplefilter('ignore')
for cls in (LTMLE, SDR):
    with pytest.MonkeyPatch.context() as patch:
        fitted=boot._fit(patch,cls.__name__,2)
        index=np.random.default_rng(7).integers(0,fitted.result.data.n,fitted.result.data.n)
        assert len(set(index))<len(index)
        gap=boot._largest_gap(boot._fast(fitted,index),boot._materialized(fitted,index))
        print(cls.__name__,'fast replicate vs subset max gap',gap,flush=True)
        assert gap<1e-9
for cls in (LTMLE,SDR):
    for missing in [False,True]:
        for cluster in [False,True]:
            for folds in [1,3]:
                d=t.sample(7)
                d['g']=np.arange(len(d))//10
                if cluster:d.loc[d.g<2,'wt']=0.
                kw=dict(outcome=['Y1','Y2'],treatment='A',baseline=['W'],weights='wt',id='g' if cluster else None)
                if missing:
                    d['C1']=1.
                    d['C2']=np.where(d.Y1==1,np.nan,(d.index%11!=0)*1.)
                    d.loc[d.C2==0,'Y2']=np.nan
                    kw['censoring']=['C1','C2']
                est=cls({'a':1,'b':0},reference='b',horizons=[2],simultaneous=False,random_state=0,
                    g_bounds=(.01,1.),outcome_learner=t.LogisticRegression(),pseudo_learner=t.LinearRegression(),
                    censoring_learner=t.LogisticRegression(),treatment_learner=t.LogisticRegression(),n_folds=folds)
                def fit(x): return est.fit(x,**kw)
                def status(r):return [(k,e.inference,e.node is not None,e.support.label) for k,e in r.estimates.items()]
                r=fit(d)
                saved=pickle.loads(pickle.dumps(r,protocol=5))
                assert status(saved)==status(r)==status(fit(d[d.wt>0].reset_index(drop=True)))
                assert constant_nodes(saved.fits['a @ t=2'])==(2,)
                replay=longitudinal_truncation_curve(saved,[(.01,1.)])
                np.testing.assert_allclose(replay.psi,[e.psi for e in r.estimates.values()],atol=1e-12,rtol=0)
                scaled=fit(d.assign(wt=1000*d.wt))
                assert status(scaled)==status(r)
                for old,new in zip(r.estimates.values(),scaled.estimates.values()):
                    np.testing.assert_allclose([old.psi,old.plugin_std_error],[new.psi,new.plugin_std_error],rtol=1e-10,atol=1e-12)
                print(cls.__name__,'missing',missing,'cluster',cluster,'folds',folds,'OK',flush=True)

