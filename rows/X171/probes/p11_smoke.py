"""X171 p11: Monte Carlo smoke of the default fit on law CT (C2 smoke rule).

python <plans>/rows/X171/probes/p11_smoke.py <n> <reps> <workers> <out.jsonl>   (from a cleverly-tmle clone)
           python <plans>/rows/X171/probes/p11_smoke.py summarize <out.jsonl>

Regimes always and never, the study engine's default configuration (cross-fitted, default
libraries). Seeds: 171_000_000 + rep, a stream of the audit's own (the study's seeds are
20,xxx,xxx). Resumes: reps already in the file are skipped. Alarm (README C2): coverage below
0.90, or |bias| above 4 MCSE and above 0.1 SD; an alarm is confirmed only by a declared study.
"""
import sys, os, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.getcwd())
import numpy as np


def one(args):
    n, rep = args
    from tests.studies import continuous_time_longitudinal as study
    from tests.studies import continuous_time_longitudinal_law as laws
    frame = laws.sample_ct(n, 171_000_000 + rep)
    t0 = time.perf_counter()
    res = study.fit_with(frame, study.engine(("always", "never")))
    return {"rep": rep, "wall_s": round(time.perf_counter() - t0, 1),
            "est": {str(k): [float(e.psi), float(e.variance)] for k, e in res.items()},
            "labels": sorted({e.support.label for e in res.values()})}


def summarize(path):
    from tests.studies import continuous_time_longitudinal_law as laws
    truth = laws.TRUTHS["ct"]
    rows = [json.loads(l) for l in open(path)]
    out = {"reps": len(rows), "alarms": [], "keys": {}}
    for k in rows[0]["est"]:
        if k not in truth:
            continue
        psi = np.array([r["est"][k][0] for r in rows]); se = np.sqrt([r["est"][k][1] for r in rows])
        sd = psi.std(ddof=1); bias = psi.mean() - truth[k]; mcse = sd / np.sqrt(len(psi))
        cov = float(np.mean(np.abs(psi - truth[k]) <= 1.959964 * se))
        rec = {"bias": round(bias, 5), "bias_mcse": round(bias / mcse, 2), "bias_sd": round(bias / sd, 3),
               "mean_se_over_sd": round(se.mean() / sd, 3), "coverage": round(cov, 3)}
        out["keys"][k] = rec
        if cov < 0.90 or (abs(bias) > 4 * mcse and abs(bias) > 0.1 * sd):
            out["alarms"].append(k)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "summarize":
        summarize(sys.argv[2]); sys.exit()
    n, reps, workers, path = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    done = set()
    if os.path.exists(path):
        done = {json.loads(l)["rep"] for l in open(path)}
    todo = [(n, r) for r in range(reps) if r not in done]
    from multiprocessing import get_context
    with get_context("spawn").Pool(workers) as pool, open(path, "a") as fh:
        for rec in pool.imap_unordered(one, todo):
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print(rec["rep"], rec["wall_s"], flush=True)
