"""Re-read the sparse-arm-support mutation controls on the step 5c dev records (step 6, B-1).

At the shipped constants (no clustered term, weighted scope, b = 0, the derived factor, k 20,
F 20 / F_att 24 / F_is 160) each record's shipped interval is its rule-v3 candidate record
(``none|weighted|+0.0``). The controls read from the records alone:

- ``raw_stratum`` (A0's replacement): the uncorrected interval (m = 1: ``psi`` plus or minus the
  reference quantile times ``se_ic``) on the clustered stratum, the supported fits with
  ``c_fac < F`` of ``STRATUM_CELLS``; it fires if either group's 99% lower end is under 0.935;
- ``A0`` (today's control): the replay at kappa = 0 equals the shipped interval, so it reads the
  shipped stratum and cannot fire;
- ``raw``: the uncorrected interval on the boundary band ``c_lab`` in ``[F, 2F)`` of
  ``L0.02_id`` and ``L0.02_noid``; fires if both groups fail 0.92;
- ``wrong_arm``: ``L0.02_id`` EY1 read with EY0's count (its multiplier, df and label), on the
  fits it newly supports; fires if the lower end is under 0.92 on at least 200 of them.

The uncorrected interval reads the cluster rule's ``t(ref_df)`` on a clustered fit and the normal
otherwise, as the library's uncorrected estimate does; ``--t`` replaces the normal by ``t(99)``,
a sensitivity for the unclustered fits. Each control's
power at the registered size is the predictive ``p_fail`` of the study.

Usage, from ``rows/X151/fixes/F5/v0212`` with the RUN library on ``PYTHONPATH``::

    python ../../F18/step6/probes/controls_reread.py <out.json> <shard root> ... [--t]
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path.cwd()))
import d2_select as d  # noqa: E402

KEY = d.ckey(("none", "weighted", 0.0))
F = 20.0
args = [a for a in sys.argv[1:] if a != "--t"]
use_t = "--t" in sys.argv
out_path, roots = args[0], args[1:]
s = d.d1._study()
Q = stats.t.ppf(0.975, 99) if use_t else stats.norm.ppf(0.975)

cells = sorted(set(s.STRATUM_CELLS) | {"L0.02_noid", "L0.03_id", "L0.04_id"})
# Load these cells' dev units only (a full dev load is 3.1 GB of JSON).
import tempfile  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="controls-reread-"))
links = []
for i, root in enumerate(roots):
    (tmp / str(i) / "dev").mkdir(parents=True)
    for path in (Path(root) / "dev").glob("S~*.jsonl*"):
        stem = path.name.rsplit(".", 3 if path.suffix == ".gz" else 2)[0]
        if stem[2:] in cells:
            (tmp / str(i) / "dev" / path.name).symlink_to(path.resolve())
    links.append(str(tmp / str(i)))
data = d.load(links, ["dev"])


def rows_of(cell: str) -> list[dict]:
    return data.get(f"S:{cell}", [])


def shipped(rec: dict) -> dict | None:
    return d.candidate_record(rec, KEY)


def pooled(members, read) -> dict:
    n = k = 0
    for cell, est in members:
        truth = d._sas_truth(f"S:{cell}")[est]
        for row in rows_of(cell):
            rec = row["variants"]["k20"].get(est)
            if rec is None:
                continue
            got = read(cell, est, rec, row, truth)
            if got is None:
                continue
            n += 1
            k += int(got)
    lo, _hi = s.cp(k, n) if n else (math.nan, math.nan)
    return {"n": n, "x": k, "coverage": k / n if n else math.nan, "lower99": lo}


def sup_lab(r: dict) -> tuple[bool, bool]:
    lab = r["lab"] == 1 or (np.isfinite(r["c_lab"]) and r["c_lab"] < F) or bool(r.get("conc", 0))
    return r["sup"] == 1, lab


def uncorrected_covers(rec: dict, truth: float) -> bool:
    """The uncorrected interval: the reference the estimate reads before the correction, the
    cluster rule's ``t(ref_df)`` on a clustered fit (``ref_df`` recorded) and the normal
    otherwise (checked against the study's ``raw_lo``/``raw_hi`` on a refit)."""
    ref = rec.get("ref_df")
    q = stats.t.ppf(0.975, ref) if ref is not None and np.isfinite(ref) else Q
    return abs(rec["psi"] - truth) <= q * rec["se_ic"]


def stratum_read(mode: str):
    def read(cell, est, rec, row, truth):
        r = shipped(rec)
        if r is None:
            return None
        sup, lab = sup_lab(r)
        if not (sup and not lab and np.isfinite(r["c_fac"]) and r["c_fac"] < F):
            return None
        if mode == "shipped":
            return r["lo"] <= truth <= r["hi"]
        return uncorrected_covers(r, truth)

    return read


def boundary_read(cell, est, rec, row, truth):
    r = shipped(rec)
    if r is None:
        return None
    sup, lab = sup_lab(r)
    if not (sup and not lab and F <= r["c_lab"] < 2 * F):
        return None
    return uncorrected_covers(r, truth)


def stratum_members(grp):
    if grp == "con":
        return [(c, "ate") for c in s.STRATUM_CELLS]
    return [(c, e) for c in s.STRATUM_CELLS for e in ("ey1", "ey0")]


band = s.BAND_BY_NAME["stratum"]
out: dict = {"key": KEY, "reference": "t(99)" if use_t else "normal", "stratum_bar": s.STRATUM_BAR}
# The registered stratum n per group: the study's expected supported count in the band.
registered = {g: s.band_counts(band, g)[2] for g in ("con", "arm")}
out["registered_stratum_N"] = registered
for mode in ("shipped", "raw_stratum"):
    groups = {}
    for grp in ("con", "arm"):
        g = pooled(stratum_members(grp), stratum_read(mode))
        g["pass_dev"] = g["lower99"] >= s.STRATUM_BAR
        g["p_fail_registered"] = s.p_fail(g["x"], g["n"], registered[grp], s.STRATUM_BAR)
        groups[grp] = g
    p_any = 1 - math.prod(1 - groups[g]["p_fail_registered"] for g in groups)
    out[mode] = {"groups": groups, "p_fire_registered": p_any}
out["A0"] = {"note": "kappa = 0 is shipped: the replay is the shipped interval", "p_fire_registered": 1 - math.prod(1 - out["shipped"]["groups"][g]["p_fail_registered"] for g in ("con", "arm"))}

bnd = s.BAND_BY_NAME["boundary"]
groups = {}
for grp in ("con", "arm"):
    members = bnd.members[grp]
    g = pooled(members, boundary_read)
    N = s.band_counts(bnd, grp)[2]
    g["p_fail_registered"] = s.p_fail(g["x"], g["n"], N)
    g["registered_N"] = N
    groups[grp] = g
out["raw"] = {"groups": groups, "p_fire_registered": math.prod(groups[g]["p_fail_registered"] for g in groups)}

# wrong_arm: L0.02_id EY1 read with EY0's count.
n = k = 0
truth = d._sas_truth("S:L0.02_id")["ey1"]
for row in rows_of("L0.02_id"):
    e1, e0 = row["variants"]["k20"].get("ey1"), row["variants"]["k20"].get("ey0")
    if e1 is None or e0 is None:
        continue
    r1, r0 = shipped(e1), shipped(e0)
    if r1 is None or r0 is None:
        continue
    sup1, lab1 = sup_lab(r1)
    _sup0, lab0 = sup_lab(r0)
    if not (sup1 and lab1 and not lab0):
        continue  # newly supported: labelled as shipped, supported with EY0's count
    q = stats.t.ppf(0.975, max(r0["df"], 1.0)) if np.isfinite(r0["df"]) else stats.norm.ppf(0.975)
    half = q * r1["se_ic"] * math.sqrt(r0["mult"])
    n += 1
    k += int(abs(r1["psi"] - truth) <= half)
R = s.BY_NAME["L0.02_id"].R
share = n / 600.0
lo = s.cp(k, n)[0] if n else math.nan
out["wrong_arm"] = {
    "n": n,
    "x": k,
    "coverage": k / n if n else math.nan,
    "lower99": lo,
    "expected_registered": R * share,
    "p_fire_registered": s.p_fail(k, n, R * share) * float(stats.binom.sf(s.NEWLY_SUPPORTED_MIN - 1, R, share)),
}
# Alternatives for the controls that lose power (step 6 explores; the declaration picks one).
def band_read(band_name: str, variant: str, mode: str):
    bnd_ = s.BAND_BY_NAME[band_name]

    def read(cell, est, rec, row, truth):
        r = shipped(rec)
        if r is None:
            return None
        sup, lab = sup_lab(r)
        if not (sup and not lab):
            return None
        c = r[bnd_.count]
        if not (np.isfinite(c) and bnd_.lo * F <= c < bnd_.hi * F):
            return None
        if variant == "k20":
            if mode == "uncorrected":
                return uncorrected_covers(r, truth)
            if mode == "unshifted":
                # The shipped interval without the calibration's variance shift: its half
                # width over sqrt(shift), the factor and df as shipped.
                mid, half = (r["lo"] + r["hi"]) / 2, (r["hi"] - r["lo"]) / 2 / math.sqrt(r["shift"])
                return abs(mid - truth) <= half
            if mode == "uncal_uncorrected":
                ref = r.get("ref_df")
                q = stats.t.ppf(0.975, ref) if ref is not None and np.isfinite(ref) else Q
                return abs(r["psi"] - truth) <= q * r["se_ic"] / math.sqrt(r["shift"])
            return r["lo"] <= truth <= r["hi"]
        other = row["variants"].get(variant, {}).get(est)
        if other is None:
            return None
        o = shipped(other)
        if o is None:
            return None
        return uncorrected_covers(o, truth) if mode == "uncorrected" else o["lo"] <= truth <= o["hi"]

    return read


alts = {}
for band_name in ("boundary", "near-floor", "stratum"):
    bnd_ = s.BAND_BY_NAME[band_name]
    for variant, mode in (
        ("k20", "uncorrected"),
        ("k20", "unshifted"),
        ("k20", "uncal_uncorrected"),
        ("raw", "shipped"),
    ):
        groups = {}
        for grp, members in bnd_.members.items():
            g = pooled(members, band_read(band_name, variant, mode))
            N = s.band_counts(bnd_, grp)[2]
            g["registered_N"] = N
            g["p_fail_registered"] = s.p_fail(g["x"], g["n"], N, bnd_.bar)
            groups[grp] = g
        pf = [groups[g]["p_fail_registered"] for g in groups]
        alts[f"{band_name}|{variant}|{mode}"] = {
            "groups": groups,
            "p_fire_both": math.prod(pf),
            "p_fire_either": 1 - math.prod(1 - x for x in pf),
        }
out["alternatives"] = alts
Path(out_path).write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
