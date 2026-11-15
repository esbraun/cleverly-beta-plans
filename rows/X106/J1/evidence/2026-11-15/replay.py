"""Spot replay of survival-ctmle study keys in one arm. Usage: replay.py ARM_ROOT.

Run with PYTHONPATH=ARM_ROOT/src:ARM_ROOT and thread variables 1. Prints one JSON line per key
with the digest of its CTMLE fit (child.py's hash, new count fields skipped).
"""
import json, os, sys, warnings

arm = sys.argv[1]
sys.argv = [sys.argv[0], arm, "replay", "0"]
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("childhash", os.path.join(os.path.dirname(os.path.abspath(__file__)), "child_hash.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
import cleverly  # noqa: E402
from tests.studies import survival_ctmle as study  # noqa: E402

assert os.path.realpath(cleverly.__file__).startswith(os.path.realpath(arm) + os.sep)
assert os.path.realpath(study.__file__).startswith(os.path.realpath(arm) + os.sep)
KEYS = [("or15_qcorrect", 0), ("or15_qcorrect", 1), ("or15_qcorrect", 2), ("or10_qcorrect_crossfit", 0),
        ("or15_qcorrect_glower", 0), ("or15_binarized", 0), ("s2_or15_qcorrect", 0)]
for scenario, r in KEYS:
    n = study.SCENARIOS[scenario][3]
    if scenario in study.GATED_SCENARIOS:
        frame, _ = study.draw_scenario(scenario, n, r)
    else:  # a reported cell draws from its own stream (study module docstring)
        frame, _ = study.draw_from_seed(scenario, n, study.stream_seed(study.STUDY, "reported", scenario, r))
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = study.fit(frame, scenario, study.CTMLE_ARM)
    parts = {name: mod.sha(getattr(result, name)) for name in ("estimates", "fits", "selection")}
    parts["warnings"] = mod.sha(sorted(f"{w.category.__name__}: {w.message}" for w in caught))
    print(json.dumps({"scenario": scenario, "replicate": r, "n": n, "parts": parts,
                      "psi": {k: float(e.psi) for k, e in result.estimates.items()}}), flush=True)
