"""Write the forecast inputs of sparse-arm-support revision X313: the pilot's readings of the clustered cells and
the committed F18 readings of the carried ones (plan 5.2).

usage: python inputs.py PILOT_UNITS F18_UNITS SHARES_JSON [--write]   (from the checkout, PYTHONPATH=.)
"""
import sys, json, math
from pathlib import Path
import numpy as np
from tests.studies import sparse_arm_support as sas

pilot, f18 = Path(sys.argv[1]), Path(sys.argv[2])


def raw(root, name):
    zs = [np.load(f, allow_pickle=False) for f in sorted((root / name).glob("*.npz"))]
    keep = [k for k in zs[0].files if k != "meta"]
    return {k: np.concatenate([z[k] for z in zs]) for k in keep}


data = {c.name: raw(pilot if c.clustered else f18, c.name) for c in sas.CELLS if (c.clustered or c.name not in sas.RERUN)}
bands = {b.name: b for b in sas.BANDS}
readings, truths = {}, sas.inputs()["truths"]
for c in sas.CELLS:
    if c.name not in data:
        continue
    for e in c.estimands:
        z = sas.arrays(c, data[c.name], e)
        sup, cov, N = sas.supported(z), sas.covers(z), len(z["psi"])
        if not sup.any():
            continue
        ok = sup & np.isfinite(sas.half_width(z))
        r = sas.se_ratio(z, ok, sas.boot_seed(c.name, e))
        d = {"N": N, "nsup": int(sup.sum()), "x": int((sup & cov).sum()), "share": float(sup.mean()), "r": r["ratio"],
             "sb": (r["ratio_ci"][1] - r["ratio_ci"][0]) / (2 * sas.Z_CONF), "med": float(np.nanmedian(z["c_lab"])),
             "source": "X313 pilot" if c.clustered else "F18 run"}
        for b in sas.BANDS:
            m = b.mask(z, c.floor(e)) & sup
            d[b.n_key], d[b.x_key] = int(m.sum()), int((m & cov).sum())
        readings[f"{c.name}/{e}"] = d
mut = {}
for name, band in (("bare", "near-floor"), ("bare_stratum", "stratum")):
    mut[name] = {}
    for g, members in bands[band].members.items():
        out = {"n": 0, "x": 0, "kept_n": 0, "kept_x": 0}
        for cn, e in members:
            c = sas.BY_NAME[cn]; z = sas.arrays(c, data[cn], e)
            m = bands[band].mask(z, c.floor(e)) & sas.supported(z) & sas.supported(z, "bare_")
            pre = "" if cn in sas.RERUN else "kept_"
            out[pre + "n"] += int(m.sum()); out[pre + "x"] += int((m & sas.covers(z, "bare_")).sum())
        mut[name][g] = out
z = sas.arrays(sas.BY_NAME["L0.02_id"], data["L0.02_id"], "ey1")
drop = (z["lab"] == 1).astype(float) - (z["wrong_arm_lab"] == 1)
mut["wrong_arm"] = {"cell": "L0.02_id", "est": "ey1", "N": len(drop), "drop": float(drop.mean()), "drop_sd": float(drop.std(ddof=1))}
ct = {e: sas.arrays(sas.BY_NAME["ct_equal100"], data["ct_equal100"], e) for e in sas.ATT4}
N = len(ct["ate"]["psi"])
mut["no_count_floor"] = {e: {"N": N, "x": int(((v["lab"] == 1) & (v["c_lab"] >= sas.BY_NAME["ct_equal100"].floor(e))).sum())} for e, v in ct.items()}
mut["no_correction"] = {}
for g, members in sas.SIDE_GROUPS.items():
    n = x = 0
    for e in members:
        v = ct[e]; m = sas.has_interval(v) & (v["c_fac"] < 2)
        n += int(m.sum()); x += int((m & sas.covers(v, "raw_")).sum())
    mut["no_correction"][g] = {"n": n, "x": x}
mut["uncal_scale"] = {}
for e in sas.UNCAL_ESTIMANDS:
    v = sas.arrays(sas.BY_NAME[sas.UNCAL_CELL], data[sas.UNCAL_CELL], e)
    b, u = sas.half_width(v), (v["uncal_hi"] - v["uncal_lo"]) / (v["hi"] - v["lo"])
    ok = np.isfinite(b) & np.isfinite(u); b, u = b[ok], (b * u)[ok]
    ratio = float(u.mean() / b.mean())
    mut["uncal_scale"][e] = {"N": int(ok.sum()), "ratio": ratio, "ratio_sd": float(np.std((u - ratio * b) / b.mean(), ddof=1))}
sides = {"N": N}
for g, members in sas.SIDE_GROUPS.items():
    sides[g] = {}
    for side, lo, hi in sas.SIDES:
        n = x = 0
        for e in members:
            v = ct[e]; m = sas.has_interval(v) & (v["c_fac"] >= lo) & (v["c_fac"] < hi)
            n += int(m.sum()); x += int((m & sas.covers(v)).sum())
        sides[g][side] = {"n": n, "x": x}
unl = {c: {e: {"N": len(v["lab"]), "x": int((v["lab"] == 0).sum())} for e in sas.ATT4 for v in [sas.arrays(sas.BY_NAME[c], data[c], e)]} for c in sas.RULE3A_CELLS}
lines = Path(sys.argv[3]).read_text().splitlines() if Path(sys.argv[3]).exists() else []
only = {k: v for line in lines for k, v in json.loads(line).items() if k != "provenance"}
shares = only.get("ct_equal100")
# The label rule did not change, so the F18 fits of iid_equal100 and the label-only fits inform its share too.
old = raw(f18, "iid_equal100")
for e in sas.ATT4:
    v = sas.arrays(sas.BY_NAME["iid_equal100"], old, e)
    u = unl["iid_equal100"][e]
    u["N"] += len(v["lab"]); u["x"] += int((v["lab"] == 0).sum())
    if "iid_equal100" in only:
        d = only["iid_equal100"][e]
        u["N"] += d["fits"]; u["x"] += d["fits"] - d["labelled"]
source = ("Revision X313. Readings of the clustered cells: the row's pilot at commit c14c0771 on its own seeds "
          "(plans rows/X313/sas/pilot.py). Readings of every other cell: the committed F18 units, which the study carries forward. "
          "unlabelled: iid_equal100 also counts the F18 fits and the label-only fits, because its label rule did not change. "
          "ct_shares: the study's `shares` command, on the library of commit c7c248486c2. truths: unchanged from revision F18.")
got = {"_source": source, "truths": truths, "readings": readings, "mutations": mut, "sides": sides, "unlabelled": unl, "ct_shares": shares}
print(json.dumps({k: got[k] for k in ("mutations", "sides", "unlabelled", "ct_shares")}, indent=1))
for c in sas.CELLS:
    if c.clustered:
        for e in c.estimands:
            d = readings.get(f"{c.name}/{e}")
            if d: print(f"{c.name:18s} {e:4s} N {d['N']} sup {d['share']:.3f} cover {d['x']/d['nsup']:.4f} ratio {d['r']:.3f} ({d['sb']:.3f}) stratum {d['xcf']}/{d['ncf']}")
if "--write" in sys.argv:
    sas.INPUTS.write_text(json.dumps(got, indent=1, sort_keys=True) + "\n", encoding="utf-8")
