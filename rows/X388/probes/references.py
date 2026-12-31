"""Run with amend.py simple. Exercise saved-fit readers using the review fixtures."""
from pathlib import Path
import inspect
import importlib

folder = Path(__file__).resolve().parents[1] / "independent-review"
exec((folder / "m1.py").read_text().split("for m,s in")[0].replace("enable()", ""))
long = {}
exec((folder / "m3.py").read_text().split("for m,s in")[0], long)
module = importlib.import_module("cleverly.validation.refute")


def operator_for(design, sampling, weights, normal, rows):
    d = np.sqrt(np.diag(normal))
    X = (design/d * np.sqrt(sampling[:,None]*weights)[...,None]).reshape(-1,len(d))
    r = np.linalg.qr(X,mode="r")
    return np.linalg.solve(r,np.linalg.solve(r.T,rows/d[:,None]))


def corrected(fn):
    src = inspect.getsource(fn)
    src = src.replace("operator = np.linalg.solve(normal, rows)",
                      "operator = operator_for(design, sampling, weights, normal, rows)")
    src = src.replace("max(1.0, float(np.max(np.abs(operator))))", "np.max(np.abs(operator))")
    context = dict(vars(module), operator_for=operator_for)
    exec(src, context)
    return context[fn.__name__]


point = corrected(module._msm_reference)
panel = corrected(module._longitudinal_msm_reference)
for m, s in [(0, 1), (310, .5), (1950, 10), (2015, 3), (0, 1e8), (0, 1e12), (0, 1e-12)]:
    x = go(m, s, 1)
    y = long["res"](m, s)
    for obj, names, old, new in [
        (x, [f"msm[{t}]" for t in x.nuisance.msm.terms], module._msm_reference, point),
        (y, ["msm_regimen[1]", "msm_regimen[always]", "msm_regimen[V]"],
         module._longitudinal_msm_reference, panel),
    ]:
        print(m, s, names, [old(obj, t).exact for t in names], [new(obj, t).exact for t in names])
    print("slope", point(x, "msm[V]").value*s)
fits = [go(0, 1e12, seed) for seed in range(388, 408)]
print("false exact", [sum(fn(x, "msm[V]").exact for x in fits)
                      for fn in (module._msm_reference, point)])
for s in (1, 1e-12):
    v = s*np.array([0.,1.,0.,1.])
    X = np.column_stack((np.ones(4),v))
    msm.check_projection_rank(X.T@X, ("1","V"))
    print("binary constant verdict",s,np.allclose(X,X[:1],rtol=0,atol=1e-12))
for s in (1, 1e-13):
    x = go(0, s, 1)
    X = x.nuisance.msm.design
    print("max row gap", np.max(abs(X-X[:1])), "slope", s*x.estimates["msm[V]"].psi)
    try:
        print("means", msm.working_model_means(x).estimate)
    except Exception as exc:
        print(type(exc).__name__, str(exc)[:120])

# Exercise the public reader before and after the two local replacements.
source = "def working_model_means(" + Path(msm.__file__).read_text(encoding="utf8").split("def working_model_means(")[1]
ctx = vars(msm).copy()
exec(source.replace("np.allclose(design, design[:1], rtol=0.0, atol=1e-12)",
                    "np.all(design == design[:1])"), ctx)
try:
    ctx["working_model_means"](x)
except msm.CapabilityError:
    print("corrected tiny design refused")
else:
    raise AssertionError("tiny modifier read as a constant")
x = go(0, 1e12, 1)
for fn in (module._msm_reference, point):
    module._msm_reference = fn
    test = module.refute(x,estimand="msm[V]",tests=("placebo",),n_replicates=20,
                         random_state=1)["placebo"]
    print("public",test.detail)
