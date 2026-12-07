"""X178 probe 3: the assessment surface on every harness composition.

For each composition (L0 learners, n=1500): validate(), diagnostics.run_all() and assess() with
default flags, then assess(include_retargets=True). Records the learner fit calls each made (the
promise: the default combined report fits no new model), wall time, status counts, and whether
summary(), summary("full"), to_frame(), next_steps(), report(name) for every ran row raise.
Run from the audit folder: python ../../rows/X178/probes/p03_surface_sweep.py [names...]
"""
import json, sys, time, traceback, warnings
warnings.simplefilter("ignore")
from harness import compositions, learners

names = sys.argv[1:] or None
out = []
for comp in compositions.by_name(names):
    rec = {"comp": comp.name}
    try:
        res = compositions.fit(comp, learners.learner_set("L0"), n=1500)
    except Exception as e:
        rec["fit_error"] = repr(e)[:300]; out.append(rec); print(json.dumps(rec)); continue
    for label, call in [("validate", lambda: res.validate()),
                        ("run_all", lambda: res.diagnostics.run_all()),
                        ("assess", lambda: res.assess()),
                        ("assess_retargets", lambda: res.assess(include_retargets=True))]:
        before = len([c for c in learners.CALLS if c["call"] == "fit"])
        t = time.perf_counter()
        try:
            rep = call()
            sub = {"wall": round(time.perf_counter() - t, 2)}
            sub["fits"] = len([c for c in learners.CALLS if c["call"] == "fit"]) - before
            fr = rep.to_frame()
            sub["status"] = fr["status"].value_counts().to_dict() if hasattr(fr, "value_counts") or True else None
            for what, f in [("summary", lambda: str(rep.summary())), ("full", lambda: str(rep.summary("full"))),
                            ("next_steps", lambda: rep.next_steps())]:
                try: f()
                except Exception as e: sub[f"{what}_error"] = repr(e)[:300]
            errs = {}
            for item in getattr(rep, "items", ()) or ():
                pass
            for row in fr.to_dict("records"):
                if row["status"] in ("passed", "failed", "warning", "completed"):
                    try:
                        rep.report(row["check"]) if label != "assess" and label != "assess_retargets" else rep.report(row["check"], surface=row["surface"])
                    except Exception as e:
                        errs[row["check"]] = repr(e)[:200]
            if errs: sub["report_errors"] = errs
        except Exception as e:
            sub = {"error": repr(e)[:400], "where": traceback.format_exc().splitlines()[-3][:200]}
        rec[label] = sub
    out.append(rec); print(json.dumps(rec, default=str), flush=True)
