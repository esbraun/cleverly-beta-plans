"""X151-F1 D2 smoke (plan rev 5.1 section 4; studies.md "Smoke" and "Measure throughput").

  python smoke.py att [--reps 50] [--jobs 4]
      (D-b)'s assertions, on seeds "d2smoke-att:": for each cell that requests `att`, on `--reps`
      replicates, the stored library label of `att` is `experimental`, and the ATE, EY1 and EY0
      estimates and influence curves are identical (to 1e-12 relative) with and without `att` in
      the request. Exits non-zero on any failure: the run must not start.
  python smoke.py read DIR
      reads a smoke run's unit files (`d2.py run --smoke --seed-prefix d2smoke: ...`): errors and
      boundary replicates, the equal-mass identity of V3, the library floors against
      cells.FLOORS, Tw's rejection share and Ktest's branch per (cell, estimand), the lead's
      supported share, CPU per replicate per cell and per kind, and bytes per replicate.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import glob  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import warnings  # noqa: E402

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cells as C  # noqa: E402
import d2  # noqa: E402
import rules as RL  # noqa: E402


def _att_one(args):
    name, rep = args
    d2.SEED_PREFIX = "d2smoke-att:"
    cell = C.BY_NAME[name]
    rng = np.random.default_rng(d2.seed_seq(name, rep))
    d, cov, cl, w = d2.point_draw(cell, rng)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r1 = d2.fit_point(cell, d, cov, rep)
        r0 = d2.fit_point({**cell, "estimands": list(C.POINT_ESTIMANDS)}, d, cov, rep)
    bad = []
    lab = d2._lib_row(r1["att"])["lib_label"]
    if lab != d2.LABEL_VOCAB.index("experimental"):
        bad.append(f"att label {d2.LABEL_VOCAB[lab]}")
    for e in C.POINT_ESTIMANDS:
        p1, p0 = float(r1[e].psi), float(r0[e].psi)
        i1 = np.asarray(r1.influence_curves[e], float); i0 = np.asarray(r0.influence_curves[e], float)
        if abs(p1 - p0) > 1e-12 * max(1.0, abs(p0)) or not np.allclose(i1, i0, rtol=1e-12, atol=1e-14):
            bad.append(f"{e}: psi {p1!r} vs {p0!r}, max curve diff {np.max(np.abs(i1 - i0)):.2e}")
    return name, rep, bad


def att(a):
    names = [c["name"] for c in C.CELLS if "att" in c["estimands"]]
    todo = [(n, r) for n in names for r in range(a.reps)]
    if a.jobs > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(a.jobs) as pool:
            res = pool.map(_att_one, todo, chunksize=5)
    else:
        res = list(map(_att_one, todo))
    fails = [(n, r, b) for n, r, b in res if b]
    for n in names:
        k = sum(1 for x in fails if x[0] == n)
        print(f"{n}: {a.reps} replicates, {k} failing")
    for n, r, b in fails[:20]:
        print("FAIL", n, r, b)
    print(f"(D-b) assertions: {len(res)} replicates over {len(names)} att cells, {len(fails)} failing")
    sys.exit(1 if fails else 0)


def read(a):
    rows, by_kind = [], {}
    for cell in C.CELLS:
        files = sorted(glob.glob(os.path.join(a.dir, cell["name"], "*.npz")))
        if not files:
            continue
        zs = [np.load(f, allow_pickle=False) for f in files]
        z = {k: np.concatenate([q[k] for q in zs]) for k in zs[0].files if k != "meta"}
        nbytes = sum(os.path.getsize(f) for f in files)
        R = z["reps"].size
        ok = np.array([e == "" for e in z["errors"]])
        cpu = float(np.mean(z["cpu"]))
        by_kind.setdefault(cell["kind"], []).append((cpu, R))
        errs = sorted({e[:120] for e in z["errors"] if e})
        line = [f"{cell['name']}: R {R}, errors {int((~ok).sum())}, cpu/rep {cpu:.3f}s, bytes/rep {nbytes / R:.0f}"]
        for j, est in enumerate(cell["estimands"]):
            if not ok.any():
                continue
            d = RL.inputs(z, ok, j, cell)
            lab = RL.candidate("lead", d)[0]
            libv = d["lib_var"]; fin = np.isfinite(libv)
            with np.errstate(invalid="ignore", divide="ignore"):
                rel = np.nanmax(np.abs(d["v3"] - libv) / np.abs(libv)) if fin.any() else np.nan
            fl = z["lib_floor"][ok, j]
            flr = "ok" if cell["kind"] == "jk1" or np.all(fl[np.isfinite(fl)] == cell["floors"][est]) else "MISMATCH"
            nb = int((z["lib_label"][ok, j] == 4).sum())
            br = np.bincount(z["kt_branch"][ok, j].astype(int), minlength=3) / ok.sum()
            line.append(f"   {est:30s} Tw rej {np.mean(d['pw'] < 0.001):.2f} | Ktest branch none/chi2/fallback "
                        f"{br[0]:.2f}/{br[1]:.2f}/{br[2]:.2f} | lead supported {np.mean(lab == 2):.2f} | "
                        f"V3 vs library max rel {rel:.1e}{' (rule 1 cell)' if cell['rule1'] else ''} | floor {flr}"
                        f"{f' | boundary {nb}' if nb else ''}")
        if errs:
            line.append(f"   errors: {errs[:3]}")
        rows.append("\n".join(line))
    print("\n".join(rows))
    print("\nCPU per replicate by kind (replicate-weighted):")
    for k, v in by_kind.items():
        c = np.array(v)
        print(f"  {k}: {np.sum(c[:, 0] * c[:, 1]) / c[:, 1].sum():.3f}s over {int(c[:, 1].sum())} replicates")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("att"); s1.add_argument("--reps", type=int, default=50); s1.add_argument("--jobs", type=int, default=4)
    s2 = sub.add_parser("read"); s2.add_argument("dir")
    a = p.parse_args()
    {"att": att, "read": read}[a.cmd](a)


if __name__ == "__main__":
    main()
