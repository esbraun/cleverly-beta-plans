"""Second probe: LB5 oracle members, IPSI oracle members, LB5c learned fits, LB4 unit weights."""
import json, sys, warnings, math
from concurrent.futures import ProcessPoolExecutor
from unittest import mock
import numpy as np
sys.path.insert(0, ".")
sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0] + "/probe2")
from tests.studies import _inverse_weight_longitudinal_laws as laws
from tests.studies import inverse_weight_calibration_longitudinal_pilot as P
import probe as Q  # probe2 helpers

STREAM = "x132-p0b3-probe"
def seed(label, i):
    return P.sample_seed(STREAM, label, i)

def full(fit):
    reading = fit.diagnostics.nuisance_models().weight_calibration
    alpha = 0.05 / max(int(reading.family_size), 1)
    ps = {t.name: (float(t.p_value) if t.tested and math.isfinite(t.p_value) else None) for t in reading.tests}
    return {"family": int(reading.family_size), "any": any(t.finding for t in reading.tests), "p": ps}

def unit_cumulative(fit, family=23):
    from cleverly.validation import _weight_longitudinal as wl
    real = wl.PairBuilder
    class Unit(real):
        def step(self, rows, label, p, r, t):
            before = len(self.parts["w"])
            super().step(rows, label, p, r, t)
            if len(self.parts["w"]) > before:
                self.parts["w"][-1] = self.obs[np.flatnonzero(rows)]
    base = P.cumulative_at(fit, family)
    with mock.patch.object(wl, "PairBuilder", Unit):
        unit = P.cumulative_at(fit, family)
    return {"base": {k: v["p"] for k, v in base.items() if isinstance(v, dict)},
            "unit": {k: v["p"] for k, v in unit.items() if isinstance(v, dict)}}

def one(task):
    kind, i = task
    if kind == "oracle_LB5":
        f, g, r = laws.simulate(laws.law("LB5"), 2000, seed(kind, i))
        spec = P.PilotGroup("x", "oracle", "LB5", 1)
        return kind, full(P._fit(spec, 0, STREAM, oracle=True, drawn=(f, g, r)))
    if kind == "ipsi_oracle":
        f, g, r = laws.simulate(laws.law("LB0"), 2000, seed(kind, i)); return kind, full(Q.ipsi(f, g, r))
    if kind == "lb5c_glm":
        from cleverly.longitudinal import LTMLE
        f, g, r = laws.simulate_competing(2000, seed(kind, i))
        learners = P._learners("glm"); learners["outcome_learner"] = __import__("cleverly.learners", fromlist=["GLM"]).GLM(family="binomial")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = LTMLE(dict(laws.REGIMENS), **learners, n_folds=P.FOLDS, g_bounds=laws.G_BOUNDS,
                        random_state=P.fit_seed(STREAM, kind, i)).fit(f, **laws.COMPETING_COLUMNS)
        return kind, full(fit)
    if kind == "ipsi_glm_LB1_4000":
        f, g, r = laws.simulate(laws.law("LB1", -2.0), 4000, seed(kind, i))
        fit = Q.ipsi(f)
        reading = fit.diagnostics.nuisance_models().weight_calibration
        return kind, {"family": int(reading.family_size), "any": any(t.finding for t in reading.tests),
                      "found": sorted(t.name for t in reading.tests if t.finding)}
    if kind == "unit_LB4":
        spec = P.GROUPS["fit-LB4--2-2000"]
        f, g, r = laws.simulate(laws.law("LB4", -2.0), 2000, seed(kind, i))
        fit = P._fit(spec, 0, STREAM, oracle=False, drawn=(f, g, r))
        return kind, unit_cumulative(fit)

if __name__ == "__main__":
    counts = dict(a.split("=") for a in sys.argv[2:])
    jobs = [(k, i) for k, c in counts.items() for i in range(int(c))]
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for n, (k, v) in enumerate(ex.map(one, jobs, chunksize=4)):
            out.setdefault(k, []).append(v)
            if n % 200 == 0:
                json.dump(out, open(sys.argv[1], "w"), default=str)
    json.dump(out, open(sys.argv[1], "w"), default=str)
