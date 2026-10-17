"""Pilot of the X26 corrected-bound cells on a stream disjoint from the declared one."""
import os, sys, time, pickle, warnings
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
import multiprocessing as mp
import numpy as np, pandas as pd
import tests.studies.omitted_variable_bound_plugin_properties as P
import tests.studies.omitted_variable_bound_plugin as S
from tests.studies.evidence.seeds import stream_seed
from cleverly.exceptions import DataError
import cleverly.sensitivity._mechanism_stack as _ms
_orig = _ms._corrected
def _novc(term, engine):
    m = _orig(term, engine)
    import dataclasses; return dataclasses.replace(m, variance_correction=0.0)
_ms._corrected = _novc

def work(key):
    scenario, rep = key
    seed = stream_seed(S.STUDY, "x26_pilot_sample", "interval_calibration", scenario, rep)
    frame, truth = S.draw_from_seed(scenario, S.PRIMARY_N, seed)
    out = {"rows": [], "nu2": [], "refused": []}
    try:
        result = S.fit(frame, scenario)
    except DataError as e:
        for token in S.PARAMETERS[scenario]:
            out["refused"].append((scenario, token, rep, "fit:" + str(e)[:90]))
        return out
    for token in S.PARAMETERS[scenario]:
        try:
            v = S.parameter_rows(result, scenario, token)
        except DataError as e:
            out["refused"].append((scenario, token, rep, str(e)[:90])); continue
        for row in S.CLAIM_ROWS:
            label = S.cell_label(scenario, token, row)
            ref = float(truth[S.estimand_key(token, row)])
            b = v.bounds[row]
            out["rows"].append(P._row(f"{label}__correctly_specified", "positive", rep, ref, b.estimate, b.std_error))
            if token in S.CONTROLLED:
                out["rows"].append(P._row(f"{label}__{S.control_kind(scenario)}", "control", rep, ref, b.estimate, b.control))
        n = v.nu2
        out["nu2"].append(dict(scenario=scenario, parameter=token, replicate=rep, truth=float(truth[S.estimand_key(token,"nu2")]),
            estimate=n.estimate, std_error=n.std_error, raw_estimate=n.raw_estimate, raw_std_error=n.raw_std_error,
            correction=n.correction, variance_correction=n.variance_correction))
    return out

if __name__ == "__main__":
    R = int(sys.argv[1]); t = time.time()
    keys = [(s, i) for i in range(R) for s in S.PARAMETERS]
    rows, nu2, refused = [], [], []
    with mp.get_context("fork").Pool(3) as pool:
        for k, o in enumerate(pool.imap_unordered(work, keys, chunksize=4)):
            rows += o["rows"]; nu2 += o["nu2"]; refused += o["refused"]
            if k % 500 == 0: print(k, len(keys), round(time.time()-t), flush=True)
    pickle.dump(dict(rows=rows, nu2=nu2, refused=refused, R=R), open(f"pilot_{R}.pkl", "wb"))
    print("elapsed", time.time() - t, flush=True)
