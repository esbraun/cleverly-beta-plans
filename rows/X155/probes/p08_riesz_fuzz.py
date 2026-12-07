"""X155 p08: the X145 fuzzer's cases, riesz_tmle only (C4): availability, planned_fits against
estimate, refusals after learner work, crashes, labels and surfaces.

From the audit folder, under a memory cap:
  PYTHONPATH=. prlimit --as=8000000000 $PY ../../rows/X155/probes/p08_riesz_fuzz.py OUT.jsonl [n]
One JSON line per (case, estimand, option set).
"""
import json
import sys
import time
import warnings

import numpy as np

import cleverly
from harness import data
from harness import fuzzer as F
from harness import learners as L

out = open(sys.argv[1], "w", encoding="utf-8")
n = int(sys.argv[2]) if len(sys.argv) > 2 else 600
OPTIONS = {"default": {}, "cross_fit=False": {"cross_fit": False}, "n_bootstrap=20": {"n_bootstrap": 20},
           "fluctuation=linear": {"fluctuation": "linear"}, "repeats=2": {"repeats": 2},
           "n_jobs=2": {"n_jobs": 2}, "analytic": "analytic", "submodel=weighted": {"submodel": "weighted"}}
counter = {"fits": 0}


class Count:
    """Counts learner fits through the harness's instrumented log size."""


def learners_for(case, frame, analytic):
    roles = [r for r in case.roles if analytic or r in ("outcome_learner", "pseudo_learner")]
    out_ = {}
    for role in roles:
        task = F.ROLE_TASKS[role]
        if task == "outcome":
            task = "classification" if case.binary_outcome else "regression"
        out_[role] = L.instrument(L.l0(task))
    return out_


for case in F.CASES:
    try:
        frame, truth = data.make(case.family, **{**case.data, "n": n, "seed": 0, "n_truth": 2000})
        keys = {k: v for k, v in truth.design.items() if k not in case.design_drop}
        if case.frame_hook:
            keys.update(case.frame_hook(frame))
        keys.update(case.design_extra)
        study = cleverly.CausalStudy(frame, design=getattr(cleverly, case.design)(**keys))
    except Exception as exc:  # noqa: BLE001
        out.write(json.dumps({"case": case.name, "stage": "study", "error": repr(exc)[:300]}) + "\n")
        continue
    for est in case.estimands:
        rec0 = {"case": case.name, "estimand": est}
        try:
            effect = study.identify(F._estimand(est))
            avail = {m.name: bool(m.available) for m in effect.available_methods()}
        except Exception as exc:  # noqa: BLE001
            out.write(json.dumps({**rec0, "stage": "identify", "error": repr(exc)[:300]}) + "\n")
            continue
        rec0["listed"] = "riesz_tmle" in avail
        rec0["available"] = avail.get("riesz_tmle")
        for opt_name, opts in OPTIONS.items():
            analytic = opts == "analytic"
            kw = {} if analytic else dict(opts)
            if analytic:
                from cleverly.riesz import AnalyticRepresenter
                kw["representer"] = AnalyticRepresenter()
            if not case.binary_outcome and "y_bounds" not in kw:
                y = frame[truth.design["outcome"]]
                kw["q_bounds"] = (float(np.nanmin(y)), float(np.nanmax(y)))
            kw.update(learners_for(case, frame, analytic))
            kw["random_state"] = 0
            rec = {**rec0, "options": opt_name}
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try:
                    p = effect.planned_fits("riesz_tmle", **kw)
                    rec["plan"] = "ok"
                    rec["planned"] = str(p)[:120]
                except Exception as exc:  # noqa: BLE001
                    rec["plan"] = type(exc).__name__
                    rec["plan_msg"] = str(exc)[:240]
                mark = L.log_offset() if hasattr(L, "log_offset") else None
                t0 = time.perf_counter()
                try:
                    res = effect.estimate("riesz_tmle", **kw)
                    rec["fit"] = "ok"
                    f = res.to_frame()
                    rec["est"] = f[[c for c in ("estimand", "psi", "std_err", "support", "inference") if c in f]].head(6).to_dict("records")
                    for surf in ("summary", "plot"):
                        try:
                            if surf == "plot":
                                import matplotlib
                                matplotlib.use("Agg")
                                import matplotlib.pyplot as plt
                                res.plot(); plt.close("all")
                            else:
                                str(res.summary())
                            rec[surf] = "ok"
                        except Exception as exc:  # noqa: BLE001
                            rec[surf] = f"{type(exc).__name__}: {str(exc)[:160]}"
                except MemoryError:
                    rec["fit"] = "MemoryError"
                except Exception as exc:  # noqa: BLE001
                    rec["fit"] = type(exc).__name__
                    rec["fit_msg"] = str(exc)[:240]
                    import traceback
                    tb = [fr for fr in traceback.extract_tb(exc.__traceback__) if "/cleverly/" in fr.filename]
                    rec["where"] = f"{tb[-1].filename.split('src/')[-1]}:{tb[-1].lineno}" if tb else None
                rec["seconds"] = round(time.perf_counter() - t0, 2)
            out.write(json.dumps(rec, default=str) + "\n")
            out.flush()
print("done")
