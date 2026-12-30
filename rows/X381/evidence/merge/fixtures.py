import inspect,warnings
import pytest
from tests.unit.test_score_silent_cells import ec,pattern,frame,pair_of,RD
warnings.simplefilter("ignore")
def mutant(name,old,new):
    orig=getattr(ec,name)
    src=inspect.getsource(orig)
    assert src.count(old)==1
    ns={}
    exec('from __future__ import annotations\n'+src.replace(old,new),vars(ec),ns)
    return ns[name]
late=mutant('_alternate_log_ratio','full = widest','full = int(span["rank"])')
raw=mutant('_corrected_scores','np.where(peaks > 0.0, peaks, 1.0)','np.ones_like(peaks)')
found=set()
for seed in [21,26,7,0,76,*range(1,300)]:
    d=frame(pattern(240,0.,1.),seed=seed)
    s=.15+.25*d.W
    run=pair_of(d.assign(S=s),'log_ratio',pytest.MonkeyPatch(),cross_fit=True,n_folds=10)
    if 'rank' not in found or seed in [21,26,7,0]:
        for shift in [1e-5,3e-6,1e-4,2e-6,6e-6,2e-5,3e-5]:
            try:a=run(s,s+shift)
            except Exception:continue
            if seed in [21,26,7,0] and shift in [1e-5,3e-6,1e-4]: print(seed,shift,a.status,a.span)
            if a.status==a.compared.status=='supported' and a.span['reduced']>0:
                print('dropped',seed,shift,a.span,flush=True)
                with pytest.MonkeyPatch.context() as m:
                    m.setattr(ec,'_alternate_log_ratio',late)
                    try:b=run(s,s+shift)
                    except Exception as e:print('late fails',seed,shift,type(e).__name__);found.add('rank');break
    if 'peaks' not in found or seed==76:
        z=.08+.22*d.W**2+.02*d.S
        def both():
            return run(s,z).compared[RD].supplies_inference and run(1e4*s,z/1e4).compared[RD].supplies_inference
        if both():
            with pytest.MonkeyPatch.context() as m:
                m.setattr(ec,'_corrected_scores',raw)
                if not both(): print('peaks',seed,flush=True);found.add('peaks')
    if len(found)==2 and seed not in [21,26,7,0]:break
