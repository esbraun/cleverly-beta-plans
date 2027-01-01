from local import monitor,calls,np,warnings
from count import settings,fit
from cleverly.validation.refute import refute
from tests.unit import test_projection_basis as t
from cleverly.estimators.serialize import dumps,loads
from cleverly.exceptions import CleverlyError
from cleverly.plotting import forest
import matplotlib
from matplotlib.backends.backend_agg import FigureCanvasAgg
def pixels(r):
    canvas=FigureCanvasAgg(forest(r))
    canvas.draw()
    return np.asarray(canvas.buffer_rgba()).copy()
with monitor(),warnings.catch_warnings():
    warnings.simplefilter("ignore")
    records=[]
    for mode in ("best","last"):
        _,r,_=fit(837409102,"scaled_var",mode,**settings(2,"external"))
        v=refute(r,estimand="msm[c]",tests=("subset",),n_replicates=3,random_state=71).tests[0]
        records.append((v.original,v.values,pixels(r)))
        print(mode,v.original,v.values)
    np.testing.assert_equal(records[0],records[1])
    print("refutation and plot matched")
    for case,opts in [("repeats",dict(repeats=2)),("fold",dict(targeting_scheme="fold"))]:
        try:
            r=t.fit(t.dosed(),columns=t.CONTINUOUS,msm=t.dose_axis()["msm"],step_bound=.05,iterate="best",**opts)
            s=loads(dumps(r))
            for k,e in r.estimates.items():
                assert s.estimates[k].psi==e.psi
            assert len(s.diagnostics.truncation_curve([.05]))>0
            print("dose",case,"passed")
        except CleverlyError as e:
            print(case,type(e).__name__,str(e)[:160])
