"""The forecast inputs of sparse-arm-support revision F18, from D-F18-2's held block (step 6).

F18 plan step 6 files the forecast from the held-out block, at the shipped constants: rule v3's
candidate ``none|weighted|+0.0`` with k 20, F 20, F_att 24, F_is 160 (X151-F5 0.2.12 step 5e).
This reads every S' cell and the block W cells ``ladder_n4000`` and ``A3_ATT`` of the held block
(seeds ``[18, 6, root, rep]``) and writes the study's ``inputs()`` keys:

- ``readings``: per (cell, estimand), ``N`` draws, the supported (``nsup``) and covered (``x``)
  fits, the SE ratio ``r`` and its bootstrap SD ``sb`` (the 99% interval's width over
  ``2 z_.995``), ``share`` = ``nsup / N``, the median ``c_lab``, and the boundary (``nb1``,
  ``xb1``), near-floor (``nnf``, ``xnf``) and stratum (``ncf``, ``xcf``) counts of the supported
  fits;
- ``rule3``: the shares with ``c_lab`` at the floor and ``iid_equal100_noid``'s width multiplier
  quantiles with their bootstrap SDs;
- ``att_pool`` and ``att_rule1``: the ATT readings in the ATT bands of D7's twelve and the E1
  eight cells, ``N`` the held draws;
- ``mutations``: ``bare`` (near-floor, neither fix), ``uncal`` (stratum, the variance at the raw
  propensity) and ``wrong_arm`` (``L0.02_id`` EY1's labelled share when it reads EY0's count).

Usage, from ``rows/X151/fixes/F5/v0212`` with the RUN library on ``PYTHONPATH``::

    python ../../F18/step6/probes/held_inputs.py <out.json> <shard root> ...
"""

import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path.cwd()))
import d2_select as d  # noqa: E402

KEY = d.ckey(("none", "weighted", 0.0))
F, F_ATT, F_IS = 20.0, 24.0, 160.0
Z975 = float(stats.norm.ppf(0.975))
out_path, roots = sys.argv[1], sys.argv[2:]
s = d.d1._study()
W_CELLS = ("ladder_n4000", "A3_ATT")

tmp = Path(tempfile.mkdtemp(prefix="held-inputs-"))
links = []
for i, root in enumerate(roots):
    (tmp / str(i) / "held").mkdir(parents=True)
    for path in (Path(root) / "held").glob("*.jsonl*"):
        stem = path.name.rsplit(".", 3 if path.suffix == ".gz" else 2)[0]
        if stem.startswith("S~") or stem[2:] in W_CELLS:
            (tmp / str(i) / "held" / path.name).symlink_to(path.resolve())
    links.append(str(tmp / str(i)))
data = d.load(links, ["held"])
tally: dict[str, int] = {}


def z_of(name: str, est: str):
    rows = data[name]
    truth = d._sas_truth(name)[est]
    raw = d._records_of(rows, "k20", est)
    recs = d._candidate_records(raw, KEY, tally)
    fl = d.floor_of(d._cross_fit(name), est, F, F_ATT, F_IS)
    z = d.arrays(recs, float(truth), fl)
    z["shift"] = np.array([float(r.get("shift") or math.nan) for r in recs])
    z["ref_df"] = np.array([float(r["ref_df"]) if r.get("ref_df") is not None else math.nan for r in recs])
    return z, fl, truth


def counts(z, mask, cov):
    return int(mask.sum()), int((mask & cov).sum())


out: dict = {"key": KEY, "block": "held", "floors": [F, F_ATT, F_IS], "readings": {}}
for name in sorted(data):
    cell = name[2:]
    ests = sorted({e for r in data[name] for e in r["variants"].get("k20", {})})
    truth_all = d._sas_truth(name)
    for est in ests:
        if est not in truth_all:
            continue
        z, fl, _t = z_of(name, est)
        if not len(z["psi"]):
            continue
        rd = d.reading(z, s.boot_seed(cell, est))
        sup = s.supported(z)
        cov = s.covers(z)
        with np.errstate(invalid="ignore"):
            c_lab, c_fac = z["c_lab"], z["c_fac"]
            b1 = sup & (c_lab >= fl) & (c_lab < 2 * fl)
            nf = sup & (c_lab >= fl) & (c_lab < 4 * fl / 3)
            cf = sup & (c_fac < fl)
        lo, hi = rd.ratio_ci99
        row = {
            "N": int(len(sup)),
            "nsup": rd.n,
            "x": rd.covered,
            "r": rd.ratio,
            "sb": (hi - lo) / (2 * float(stats.norm.ppf(0.995))),
            "share": rd.n / len(sup),
            "med": float(np.nanmedian(c_lab)),
            "source": "D-F18-2 held, shipped constants",
        }
        for key_n, key_x, m in (("nb1", "xb1", b1), ("nnf", "xnf", nf), ("ncf", "xcf", cf)):
            row[key_n], row[key_x] = counts(z, m, cov)
        out["readings"][f"{cell}/{est}"] = row

# rule 3'
rule3: dict = {"shares": {}, "multiplier": {}}
for cell in s.RULE3_CELLS:
    rule3["shares"][cell] = {}
    for est in s.ATT4:
        z, fl, _t = z_of(f"S:{cell}", est)
        rule3["shares"][cell][est] = {"N": int(len(z["psi"])), "x": int(np.sum(np.nan_to_num(z["c_lab"], nan=-1) >= fl))}
rng = np.random.default_rng(20261221)
for est in s.ATT4:
    z, _fl, _t = z_of("S:iid_equal100_noid", est)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = (z["hi"] - z["lo"]) / (2 * Z975 * z["se_ic"])
    m = m[np.isfinite(m)]
    boots = np.array([np.quantile(rng.choice(m, m.size), [0.5, 0.9]) for _ in range(2000)])
    rule3["multiplier"][est] = {
        "n": int(m.size),
        "median": float(np.quantile(m, 0.5)),
        "median_sd": float(boots[:, 0].std(ddof=1)),
        "p90": float(np.quantile(m, 0.9)),
        "p90_sd": float(boots[:, 1].std(ddof=1)),
    }
out["rule3"] = rule3

# the ATT gates' readings
att_pool, att_rule1 = {}, {}
for cell in s.ATT_POOL_D7:
    z, fl, _t = z_of(f"S:{cell}", "att")
    sup, cov, c = s.supported(z), s.covers(z), z["c_lab"]
    with np.errstate(invalid="ignore"):
        n1, x1 = counts(z, sup & (c >= fl) & (c < 2 * fl), cov)
        n2, x2 = counts(z, sup & (c >= 2 * fl), cov)
    att_pool[cell] = {"N": int(len(c)), "n1": n1, "x1": x1, "n2": n2, "x2": x2}
    if cell in s.ATT_POOL:
        bands = {}
        for band, lo, hi in s.ATT_RULE1_BANDS:
            with np.errstate(invalid="ignore"):
                n, x = counts(z, sup & (c >= lo * fl) & (c < hi * fl), cov)
            bands[band] = {"n": n, "x": x}
        att_rule1[cell] = {"N": int(len(c)), "bands": bands}
out["att_pool"], out["att_rule1"] = att_pool, att_rule1


# the mutations the records replay
def neither_covers(z):
    q = np.where(np.isfinite(z["ref_df"]), stats.t.ppf(0.975, np.where(np.isfinite(z["ref_df"]), z["ref_df"], 1)), Z975)
    with np.errstate(invalid="ignore"):
        return np.abs(z["psi"] - z["truth"]) <= q * z["se_ic"] / np.sqrt(z["shift"])


def uncal_covers(z):
    mid, half = (z["lo"] + z["hi"]) / 2, (z["hi"] - z["lo"]) / 2 / np.sqrt(z["shift"])
    with np.errstate(invalid="ignore"):
        return np.abs(mid - z["truth"]) <= half


mutations: dict = {}
for name, band_name, read in (("bare", "near-floor", neither_covers), ("uncal", "stratum", uncal_covers)):
    band = s.BAND_BY_NAME[band_name]
    mutations[name] = {}
    for grp, members in band.members.items():
        n = x = 0
        for cell, est in members:
            z, fl, _t = z_of(f"S:{cell}", est)
            sup = s.supported(z)
            with np.errstate(invalid="ignore"):
                c = z[band.count]
                m = sup & (c >= band.lo * fl) & (c < band.hi * fl)
            nk, xk = counts(z, m, read(z))
            n, x = n + nk, x + xk
        mutations[name][grp] = {"n": n, "x": x}
z1, fl, _t = z_of("S:L0.02_id", "ey1")
z0, _fl, _t = z_of("S:L0.02_id", "ey0")
lab1 = (z1["lab"] == 1).astype(float)
lab_mut = (np.nan_to_num(z0["c_lab"], nan=np.inf) < fl).astype(float)  # EY1 reading EY0's count
diff = lab1 - lab_mut
mutations["wrong_arm"] = {
    "cell": "L0.02_id",
    "est": "ey1",
    "N": int(diff.size),
    "drop": float(diff.mean()),
    "drop_sd": float(diff.std(ddof=1)),
    "labelled_shipped": float(lab1.mean()),
    "labelled_mutated": float(lab_mut.mean()),
}
out["mutations"] = mutations
Path(out_path).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "readings"}, indent=1))
print(len(out["readings"]), "readings")
