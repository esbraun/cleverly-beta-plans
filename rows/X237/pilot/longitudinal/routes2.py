"""Policy, incremental, weighted and parametric g-formula fits on the law of law.py. d is the columns fitted (treatment columns included), m the rows fitted (Kish size when weighted)."""
import law
from law import *
from scipy.stats import binom
from cleverly.interventions import Incremental, Stochastic
from cleverly.longitudinal import DynamicRegimen, ParametricGFormula
def mix(K, pr): return sum(binom.pmf(j, K, pr) * risk(K, j) for j in range(K + 1))
def node(pr): return Stochastic(lambda frame: np.column_stack([np.full(len(frame), 1 - pr), np.full(len(frame), pr)]), f"p{pr}", density_kind="known")
def one(arg):
    c, i = arg; rng = np.random.default_rng([237, 20261223, 11, zlib.crc32(c["name"].encode()), i]); r = dict(cell=c["name"], i=i); K = c["K"]; rt = c["route"]
    g = GLM() if c.get("mech") == "logit" else DummyClassifier(strategy="prior")
    kw = dict(outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=g, n_folds=1, simultaneous=False, random_state=i)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            f, roles = draw(c, rng); n = len(f); A = f[roles["treatment"]].to_numpy(); fol = [int((A == a).all(1).sum()) for a in (1, 0)]
            stat = {"always": (1,) * K, "never": (0,) * K}; r["m"] = [n, n]; t1, t0 = risk(K, K), risk(K, 0); first, vs = "always", None
            if rt in ("weights", "weights-sdr"):
                w = np.exp(rng.normal(size=n) * np.sqrt(np.log(1.25))); f["w"] = w; r["m"] = [int(m * .8) for m in fol]
                res = (LTMLE if rt == "weights" else SDR)(stat, reference="never", **kw).fit(f, **roles, weights="w")
            elif rt in ("stoch", "stoch-sdr"):
                reg = [DynamicRegimen("p7", (node(.7),) * K), DynamicRegimen("p3", (node(.3),) * K)]; t1, t0 = mix(K, .7), mix(K, .3); first = "p7"
                res = (LTMLE if rt == "stoch" else SDR)(reg, reference="p3", **kw).fit(f, **roles)
            elif rt == "ipsi":
                res = IPSI([Incremental(1.0), Incremental(3.0)], reference=Incremental(1.0).name, **kw).fit(f, **roles); t1, t0 = mix(K, .75), mix(K, .5); first = Incremental(3.0).name
            elif rt == "gform":
                kw.pop("n_folds"); kw.pop("pseudo_learner"); res = ParametricGFormula(stat, reference="never", n_draws=10, **kw).fit(f, **roles)
            r["names"] = list(res.estimates); est = res.estimates; lv = [k for k in est if first in k and " vs " not in k]; ct = [k for k in est if " vs " in k]
            for key, nm, t in (("lev", lv[0], t1), ("ate", ct[0], t1 - t0)):
                e = est[nm]; r[key] = [e.psi - t, e.std_error, *[b - t for b in e.ci]]; r["lab"] = e.support.label; r["row"] = e.support.row
        except Exception as x: r["fail"] = f"{type(x).__name__}: {x}"[:300]
    return r
law.one = one
C = []
for rt in ("weights", "weights-sdr"): C += [dict(name=f"{rt}-r{x}", route=rt, K=2, n=2500, p=round(x * 500)) for x in (.02, .1)]
for rt in ("stoch", "stoch-sdr", "ipsi", "gform"): C += [dict(name=f"{rt}-r{x}", route=rt, K=2, n=n, p=round(x * n) - 2) for x, n in ((.02, 1000), (.1, 1000))]
if __name__ == "__main__":
    run([c for c in C if len(sys.argv) < 4 or sys.argv[3] in c["name"]], int(sys.argv[2]), sys.argv[1])
