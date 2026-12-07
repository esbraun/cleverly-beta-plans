"""X151-F1 D1 smoke (plan section 4, studies.md "Smoke" and "Measure throughput").

  python smoke.py icc --law re+ --tau0 X --tau1 Y [--design equal100] [--reps 40]
      mean one-way ANOVA ICC of the library's ATE and EY1 curves (family.icc via cand3) over
      replicates of a cell's law; used to set RE_PLUS and CT_PLUS in cells.py
  python smoke.py read DIR
      reads a smoke run's unit files: errors, the equal-mass identity (V0 to V3 against the
      library's variance, V3t where Ktest does not reject, rel. 1e-12), the library floors against
      cells.FLOORS, today's control against the library label, curve ICC per cell, CPU per
      replicate per cell kind, bytes per replicate
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import glob  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402

import numpy as np  # noqa: E402

import cells as C  # noqa: E402
import d1  # noqa: E402
import family as F  # noqa: E402


def icc_ltmle(a):
    C.LTMLE_RE_PLUS.update(tau0=a.tau0, tau1=a.tau1, lam=a.lam)
    d1._LT_TRUTH.clear()
    cell = {"name": f"icc_{a.law}_{a.design}", "law": a.law, "design": a.design, "kind": "ltmle",
            "estimands": list(C.LTMLE_ESTIMANDS)}
    out = {e: [] for e in cell["estimands"]}
    t = time.process_time()
    for rep in range(a.reps):
        ss = d1.seed_seq(cell["name"], rep)
        frame, truth, ids = d1.ltmle_draw(cell, np.random.default_rng(ss), int(ss.generate_state(1, dtype=np.uint32)[0]))
        r = d1.fit_ltmle(frame, int(ids.max()) + 1)
        m = np.bincount(ids).astype(float)
        for e in cell["estimands"]:
            out[e].append(F.icc(np.asarray(r.influence_curves[e], float), ids, m))
    res = {e: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v)))) for e, v in out.items()}
    print(json.dumps({"law": a.law, "design": a.design, "tau0": a.tau0, "tau1": a.tau1, "lam": a.lam, "reps": a.reps,
                      "icc_mean_se": res, "truth": d1.ltmle_offset_truths() if a.law == "ltmle_re+" else None,
                      "cpu_per_rep": (time.process_time() - t) / a.reps}))


def icc_cmd(a):
    if a.law.startswith("ltmle_"):
        return icc_ltmle(a)
    if a.law == "re+":
        C.RE_PLUS.update(tau0=a.tau0, tau1=a.tau1, lam=a.lam)
    elif a.law == "ct+":
        C.CT_PLUS.update(tau0=a.tau0)
    est = ("ate", "ey1", "ey0", "att") if a.law in ("ct", "ct+") else ("ate", "ey1", "ey0")
    cell = {"name": f"icc_{a.law}_{a.design}", "law": a.law, "design": a.design, "kind": "point", "estimands": list(est)}
    out = {e: [] for e in est}
    t = time.process_time()
    for rep in range(a.reps):
        rng = np.random.default_rng(d1.seed_seq(cell["name"], rep))
        d, cov, cl, w = d1.point_draw(cell, rng)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = d1.fit_point(cell, d, cov, rep)
        m = np.bincount(cl).astype(float)
        for e in est:
            out[e].append(F.icc(np.asarray(r.influence_curves[e], float), cl, m))
    res = {e: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v)))) for e, v in out.items()}
    print(json.dumps({"law": a.law, "design": a.design, "tau0": a.tau0, "tau1": a.tau1, "lam": getattr(a, "lam", 0.0), "reps": a.reps,
                      "icc_mean_se": res, "cpu_per_rep": (time.process_time() - t) / a.reps}))


def read_cmd(a):
    rows = {}
    for f in sorted(glob.glob(os.path.join(a.dir, "*", "*.npz"))):
        z = np.load(f, allow_pickle=False)
        name = os.path.basename(os.path.dirname(f))
        rows.setdefault(name, []).append((z, os.path.getsize(f)))
    kinds = {}
    worst = {}
    print("| cell | reps | errors | curve ICC (ATE, EY1) | lib floors | max rel. identity diff (V0, V1, V2, V3, V3t*) | today vs library label | CPU s/rep | kB/rep |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for name in sorted(rows, key=lambda n: [c["name"] for c in C.CELLS].index(n)):
        cell = C.BY_NAME[name]
        zs = [z for z, _ in rows[name]]; nbytes = sum(b for _, b in rows[name])
        reps = sum(len(z["reps"]) for z in zs)
        err = [e for z in zs for e in z["errors"] if e]
        cpu = np.concatenate([z["cpu"] for z in zs])
        rho = np.concatenate([z["rho"] for z in zs]); var = np.concatenate([z["var"] for z in zs])
        lib = np.concatenate([z["lib_var"] for z in zs]); rej = np.concatenate([z["rej"] for z in zs])
        lfl = np.concatenate([z["lib_floor"] for z in zs]); lab = np.concatenate([z["label"] for z in zs])
        llab = np.concatenate([z["lib_label"] for z in zs])
        est = cell["estimands"]
        ie = [est.index(e) for e in est if e in ("ate", "ey1", "ate_regimen[always vs never]", "ey_regimen[always]")]
        icc = ", ".join(f"{np.nanmean(rho[:, j]):.3f}" for j in ie)
        floors = {e: sorted({int(x) for x in lfl[:, j] if np.isfinite(x)}) for j, e in enumerate(est)}
        fl_ok = all(floors[e] in ([cell["floors"][e]], []) for e in est) if cell["kind"] != "jk1" else True
        keep = [j for j, e in enumerate(est) if e != "att"]   # ATT's centring mass is never equal
        var, lib, rej = var[:, keep], lib[:, keep], rej[:, keep]
        rel = np.abs(var[..., :4] - lib[..., None]) / lib[..., None]
        relt = np.where(rej == 0, np.abs(var[..., 5] - lib) / lib, 0.0)
        mx = [np.nanmax(rel[..., i]) for i in range(4)] + [np.nanmax(relt)]
        if cell["rule1"] or name.startswith("ctk") or name in ("ct_equal100", "ct_equal40"):
            worst[name] = mx
        # today's control (candidate 0) against the library's label, where the library supports the row
        sup_lib = llab == d1.LABEL_VOCAB.index("supported")
        agree = np.mean((lab[..., 0] == F.SUPPORTED)[sup_lib]) if sup_lib.any() else float("nan")
        today_sup = np.mean(lab[..., 0] == F.SUPPORTED)
        kinds.setdefault(cell["kind"], []).append(cpu)
        print(f"| {name} | {reps} | {len(err)} | {icc} | {'ok' if fl_ok else floors} | "
              f"{', '.join(f'{x:.1e}' for x in mx)} | today supported {today_sup:.2f}; where library supported, today supported {agree:.2f} | "
              f"{cpu.mean():.3f} | {nbytes / reps / 1024:.1f} |")
        if err:
            print("   errors:", sorted(set(e[:120] for e in err))[:3])
    print()
    for k, v in kinds.items():
        v = np.concatenate(v); print(f"kind {k}: CPU s/rep mean {v.mean():.3f}, median {np.median(v):.3f}, n {v.size}")
    print("identity cells (max rel. diff V0..V3, V3t where not rejected):",
          {k: max(v[:4]) for k, v in worst.items()})


def pilot_cmd(a):
    """Coverage and SE ratio per candidate over every replicate of one cell's pilot unit files."""
    from scipy import stats
    zs = [np.load(f) for f in sorted(glob.glob(os.path.join(a.dir, a.cell, "*.npz")))]
    meta = json.loads(str(zs[0]["meta"]))
    cell = C.BY_NAME[a.cell]
    ok = np.concatenate([z["errors"] for z in zs]) == ""
    print(f"{a.cell}: {ok.sum()} replicates, {(~ok).sum()} errors, seed prefix {meta.get('seed_prefix')!r}")
    print("| candidate | estimand | supported share | coverage (99% CP) | SE ratio | median K |")
    print("| --- | --- | --- | --- | --- | --- |")
    for c, (V, K) in enumerate(F.CANDIDATES):
        if not (c == 0 or V in ("V3", "V3c", "V3tc") and K in ("K0_css", "K0_ik", "Krho_css", "Krho_ik", "KA_css", "KA_ik", "Ktest_css")):
            continue
        for j, e in enumerate(cell["estimands"]):
            psi = np.concatenate([z["psi"] for z in zs])[ok, j]; tr = np.concatenate([z["truth"] for z in zs])[ok, j]
            hw = np.concatenate([z["hw"] for z in zs])[ok, j, c].astype(float)
            lab = np.concatenate([z["label"] for z in zs])[ok, j, c]
            var = np.concatenate([z["var"] for z in zs])[ok, j]
            kv = np.concatenate([z["K"] for z in zs])[ok, j, F.count_column(V, K)]
            base = V[:-1] if V.endswith("c") and V != "V0" else V
            se = np.sqrt(var[:, F.VARIANCES.index(base)])
            cov = np.where(np.isfinite(hw), np.abs(psi - tr) <= hw, False)
            n, k = cov.size, int(cov.sum())
            lo = stats.beta.ppf(0.005, k, n - k + 1); hi = stats.beta.ppf(0.995, k + 1, n - k)
            r = np.sqrt(np.nanmean(se ** 2)) / np.std(psi, ddof=1)
            print(f"| {V}/{K} | {e} | {np.mean(lab == F.SUPPORTED):.3f} | {k / n:.3f} ({lo:.3f}, {hi:.3f}) | {r:.3f} | {np.median(kv):.2f} |")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("icc"); s.add_argument("--law", required=True); s.add_argument("--design", default="equal100")
    s.add_argument("--tau0", type=float); s.add_argument("--tau1", type=float, default=0.0); s.add_argument("--lam", type=float, default=0.0); s.add_argument("--reps", type=int, default=40)
    s = sub.add_parser("read"); s.add_argument("dir")
    s = sub.add_parser("pilot"); s.add_argument("dir"); s.add_argument("--cell", default="re+_fewlarge")
    a = p.parse_args()
    {"icc": icc_cmd, "read": read_cmd, "pilot": pilot_cmd}[a.cmd](a)


if __name__ == "__main__":
    main()
