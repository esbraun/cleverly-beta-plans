import sys; sys.path[:0]=[__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','X422','probes')]
import warnings; from base import draw; from tests.unit._capability_sweep_support import _iptw; import numpy as np
for c in (1,.01,.002,1e-4):
    k=0;u=0;rel=0
    for i in range(20):
        d,p=draw(i,600,.5)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            f=_iptw(random_state=1,g_bounds=(1e-8,1-1e-8)).fit(d.assign(Y=d.Y*c),outcome='Y',treatment='A',treatment_probabilities=np.c_[1-p,p]).single()
        k+=any('max_iter' in str(v.message) for v in w); e=f.estimates['ate']; u+=e.support.label!='supported'
    print('scale',c,'warned',k,'of 20; label',e.support.label,'solved',f.extra['adaptive_iptw'].stop,[ (v.category.__name__,str(v.message)[:200]) for v in w][:2],flush=True)
