"""StudyProtocol round trips and fingerprint; public utils on edge inputs."""
import warnings, json
import numpy as np, pandas as pd
from _common import run
from cleverly import StudyProtocol, CausalStudy, PointTreatment, ATE
import cleverly.utils as u
kw = dict(target_population="Adults", eligibility=["a"], time_zero="t0", treatment_strategies=["N", "U"], treatment_versions=["2 calls", "none"], outcome="score", horizon="30 d", intercurrent_event_handling=["x"], interference_unit="patient", assumption_rationale=["r"])
p = StudyProtocol(**kw)
run("to_dict/from_dict round trip equal", lambda: StudyProtocol.from_dict(p.to_dict()) == p)
run("canonical_json stable keys", lambda: json.loads(p.canonical_json) == p.to_dict())
run("fingerprint equal for list vs tuple input", lambda: StudyProtocol(**{**kw, "eligibility": ("a",)}).fingerprint == p.fingerprint)
run("unicode fields", lambda: StudyProtocol(**{**kw, "outcome": "Wert ≥ 3 — naïve"}).fingerprint)
run("blank text refused type", lambda: StudyProtocol(**{**kw, "outcome": "  "}))
run("string for a sequence refused type", lambda: StudyProtocol(**{**kw, "eligibility": "a"}))
run("mismatched versions refused type", lambda: StudyProtocol(**{**kw, "treatment_versions": ["x"]}))
run("from_dict extra key", lambda: StudyProtocol.from_dict({**p.to_dict(), "extra": 1}))
run("from_dict missing schema", lambda: StudyProtocol.from_dict({k: v for k, v in p.to_dict().items() if k != "schema_version"}))
run("protocol not a StudyProtocol", lambda: CausalStudy(pd.DataFrame({"Y":[0,1]*10,"A":[0,1]*10,"W":range(20)}), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W",)), protocol={"a": 1}))
run("summary_lines", lambda: p.summary_lines()[:2])
run("hash(protocol)", lambda: hash(p))
# utils
run("expit extreme", lambda: u.expit(np.array([-1000., 0., 1000.])).tolist())
run("logit 0/1", lambda: u.logit(np.array([0., 0.5, 1.])).tolist())
run("bound", lambda: u.bound(np.array([-1., .5, 2.]), (0.0, 1.0)).tolist())
run("bound reversed", lambda: u.bound(np.array([-1., .5, 2.]), (1.0, 0.0)).tolist())
run("shrink_probabilities", lambda: u.shrink_probabilities(np.array([0., 1., 0.5])).tolist())
run("resolve_g_bounds auto", lambda: u.resolve_g_bounds("auto", 1000))
run("resolve_g_bounds tuple", lambda: u.resolve_g_bounds((0.05, 0.95), 1000))
run("resolve_g_bounds bad", lambda: u.resolve_g_bounds((0.9, 0.1), 1000))
run("resolve_g_bounds n=2", lambda: u.resolve_g_bounds("auto", 2))
run("resolve_n_jobs(-1)", lambda: u.resolve_n_jobs(-1))
run("resolve_n_jobs(0)", lambda: u.resolve_n_jobs(0))
run("resolve_n_jobs(None)", lambda: u.resolve_n_jobs(None))
run("resolve_backend('modin')", lambda: u.resolve_backend("modin"))
run("OutcomeScaler", lambda: (lambda s: (s.transform(np.array([0., 5., 10.])).tolist()))(u.OutcomeScaler.fit(np.array([0., 10.])) if hasattr(u.OutcomeScaler, "fit") else u.OutcomeScaler(0.0, 10.0)))
run("as_frame numpy", lambda: u.as_frame(np.zeros((2, 2))))
run("column_array missing column", lambda: u.column_array(u.as_frame(pd.DataFrame({"a": [1]})), "b"))
