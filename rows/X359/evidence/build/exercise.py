"""End-to-end challenges. A new tmp folder is required for saves."""
import sys, inspect, warnings
from pathlib import Path
import cleverly
from tests.unit import test_drtmle_projection_once as p,test_projection_deciding_outputs as d
import pytest,numpy as np
print(Path(cleverly.__file__).relative_to(Path.cwd()).as_posix())
warnings.simplefilter("ignore")
fn=d.test_the_mechanism_corrections_are_small_beside_the_priced_pieces
env=vars(d).copy()
exec(inspect.getsource(fn).replace("        assert np.std(fixed", "        print(name,np.std(fixed[:,column])/np.std(result.estimates[name].influence_curve))\n        assert np.std(fixed"),env)
with pytest.MonkeyPatch.context() as m:
    env[fn.__name__](m)
folder=Path("tmp")/sys.argv[1]
folder.mkdir()
for known in (True,False):
    for i,guard in enumerate(p.GUARDS):
        f=p.sample(n=500)
        f["unit"]=f.index//5
        f["wt"]=np.where(f.V>0,1.,2.)
        f["site"]=f.index%2
        for j,inputs in enumerate([{},{"id":"unit"},{"weights":"wt"},{"id":"unit","weights":"wt","weights_estimated":True}]):
            if "weights" in inputs and known:
                inputs["mechanism_law"]="target"
            r=p.build(f,known,guard,inputs=inputs,n_bootstrap=2)
            assert all(e.bootstrap is not None for e in r.estimates.values())
            for fit in (r,cleverly.load(r.save(folder/f"fit-{known}-{i}-{j}.joblib"))):
                np.testing.assert_array_equal(p.point(fit),p.point(r))
                np.testing.assert_array_equal(p.curve(fit),p.curve(r))
                assert fit.validate()["score_equations"]
                if p.fluct(fit).reduction is not None:
                    assert fit.diagnostics.corrections().passed
                replay=fit.estimator.retarget(fit.data,fit.nuisance,estimands=("cate_projection",))[0]
                np.testing.assert_allclose([e.psi for e in replay.values()],p.point(r),atol=1e-10)
                assert len(fit.diagnostics.truncation_curve(bounds=[.01,.02]).to_frame())==6
            print("ok",known,guard,j,[e.inference for e in r.estimates.values()])
        for mode in ("strata","missing"):
            frame=f.copy()
            inputs={}
            if mode=="missing":
                frame.loc[0,"Y"]=np.nan
                frame["observed"]=frame.Y.notna().astype(int)
                inputs["delta"]="observed"
            else:
                frame["W"]=frame.site
                inputs["strata"]=["W"]
            try:
                p.build(frame,known,guard,inputs=inputs,n_bootstrap=2)
            except Exception as e:
                print(mode,known,guard,type(e).__name__,str(e)[:120])
            else: raise AssertionError(mode)
