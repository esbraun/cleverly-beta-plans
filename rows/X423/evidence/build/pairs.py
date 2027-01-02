"""Run the plan's matched pairs. Pass the equal-penalty scratch battery."""
import sys,runpy
from pathlib import Path
folder=Path(__file__).parents[2]/"probes"
sys.path.insert(0,str(folder))
for name in ("check","sample","limits","routes","stops"):
    sys.modules.pop("check",None)
    print(name,flush=True)
    source=(folder/f"{name}.py").read_text()
    if name=="sample":
        source=source.replace("x=np.array(rows)","x=np.array(rows)\n    assert len(x)==20 and x.max()<=1e-6")
    if name=="routes":
        source=source.replace("    a,b=fit(data),fit(p)",'''    a,b=fit(data),fit(p)
    for left,right in zip(a.estimates.values(),b.estimates.values(),strict=True):
        assert abs(left.psi-right.psi)<=1e-8
        assert t["metadata"](left)==t["metadata"](right)
        if case!="cv":
            x,y=left.influence_curve,right.influence_curve
            np.testing.assert_allclose(y[:len(x)]*len(x)/len(y),x,atol=1e-7,rtol=1e-7)
            np.testing.assert_allclose(y[len(x):],0,atol=1e-10)
    loaded=loads(dumps(b))
    for k,e in b.estimates.items():
        np.testing.assert_array_equal(e.influence_curve,loaded.estimates[k].influence_curve)
    assert not loaded.diagnostics.nuisance_models().representer_frame().empty''').replace("        print(case,type(exc)",'        if case!="constant":raise\n        print(case,type(exc)')
    exec(compile(source,name,"exec"),{"__name__":"__main__"})
