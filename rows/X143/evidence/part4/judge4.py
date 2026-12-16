"""Judge the X143 part 4 gate outputs against plan-part4.md rev 3.1 section 5.

  python judge4.py [group ...]      reads gate<group>.out beside this file; prints one line per cell

The lines are the plan's table, fixed before the head was measured.  Copies are the peak above
the pre-call RSS over one design copy, n d 8 bytes with d including the intercept.
"""

import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GB = 3000.0  # MB: the 3 GB lines
D4_YES, D4_NO = 144.5, 72.2
VALUES = ("nu2", "nu2_correction", "lower", "upper", "ci_lower", "ci_upper")


def blocks(group):
    """{(commit, kind, pickle, key): {"calls": [...], "summary": {...}}} and the kappa readings."""
    out, kappa, header = {}, {}, None
    for line in (HERE / f"gate{group}.out").read_text().splitlines():
        if line.startswith("== "):
            m = re.match(r"== (\w+) (\w+) (\S+)(?: (\d+))?(?: (.*?))? load ", line)
            commit, mode, path, reps, key = m.groups()
            pickle = Path(path).name
            kind = "memory" if reps == "0" else "timing"
            header = (commit, mode, pickle, kind, (key or "").strip())
            if mode == "call":
                out.setdefault(header, {"calls": [], "summary": None, "load": line.split(" load ")[1]})
        elif line.startswith("{") and header is not None:
            record = json.loads(line)
            if header[1] == "kappa":
                kappa[header[2]] = record.get("kappa")
            elif header[1] == "call":
                out[header]["calls"].append(record)
        elif line.startswith("SUMMARY ") and header is not None:
            out[header]["summary"] = json.loads(line[8:])
    return out, kappa


def get(table, commit, pickle, kind, key=""):
    for (c, mode, pk, k, ky), value in table.items():
        if c == commit and pk == pickle + ".pkl" and k == kind and (not key or ky == key):
            return value
    raise KeyError((commit, pickle, kind, key))


def verdict(ok):
    return "pass" if ok else "MISS"


def exponent(x, y):
    return float(np.polyfit(np.log(x), np.log(y), 1)[0])


def judge_a():
    t, _ = blocks("A")
    rows = []

    def cell(pk):
        s = get(t, "head", pk, "timing")["summary"]
        m = get(t, "head", pk, "memory")
        ms = m["summary"]
        last = m["calls"][-1]
        return s, ms, last

    for name, pk, line, copies in (
        ("A1", "n100000_p100_f10_k2_nc", 60.0, 1.0),
        ("A2", "n100000_p100_f10_k3_nc", 65.0, 2.0),
    ):
        s, ms, last = cell(pk)
        corrected = last["refusal"] is None and last["nu2_correction"] is not None
        hwm_gap = abs(ms["hwm_copies"] - ms["peak_copies"])
        ok = (
            s["warm_median_s"] <= line
            and ms["peak_copies"] <= copies
            and ms["peak_max_MB"] <= GB
            and hwm_gap <= 0.1
            and corrected
        )
        rows.append(
            f"{name} time {s['warm_median_s']:.2f} s (line {line}; warm {s['warm_s']}, cold "
            f"{s['cold_s']}); peak {ms['peak_copies']:.2f} copies ({ms['peak_max_MB']} MB, line "
            f"{copies}); VmHWM {ms['hwm_copies']:.2f} (gap {hwm_gap:.2f}); correction "
            f"{last['nu2_correction']} -> {verdict(ok)}"
        )
    ladder = [10000, 30000, 100000, 300000]
    times, peaks, copies_n = [], [], []
    for n in ladder:
        s, ms, _ = cell(f"n{n}_p100_f10_k2_nc")
        times.append(s["warm_median_s"])
        peaks.append(ms["peak_max_MB"])
        copies_n.append(ms["peak_copies"])
    slope, intercept = np.polyfit(ladder, peaks, 1)
    at_1m = intercept + slope * 1e6
    n_exp = exponent(ladder, times)
    ok = max(copies_n) <= 8 and at_1m <= 8000 and n_exp <= 1.3
    rows.append(
        f"A3 times {times} s; copies {copies_n}; peak line {intercept:.0f} MB + "
        f"{slope * 1e3:.3f} MB per 1k rows -> {at_1m:.0f} MB at 1M (line 8000); n exponent "
        f"{n_exp:.3f} (line 1.3) -> {verdict(ok)}"
    )
    ps = [20, 100, 300]
    times = []
    for p in ps:
        s, ms, last = cell(f"n100000_p{p}_f10_k2_nc")
        times.append(s["warm_median_s"])
    ds = [72, 356, 1052]
    p_exp = exponent(ps, times)
    hwm_gap = abs(ms["hwm_copies"] - ms["peak_copies"])
    ok = p_exp <= 1.5 and ms["peak_copies"] <= 1.25 and ms["peak_max_MB"] <= GB and hwm_gap <= 0.1
    t300 = times[-1]
    rows.append(
        f"A4 times {times} s; p exponent {p_exp:.3f} (against d {exponent(ds, times):.3f}; "
        f"local {exponent(ps[:2], times[:2]):.2f}, {exponent(ps[1:], times[1:]):.2f}; line 1.5); "
        f"p=300 peak {ms['peak_copies']:.2f} copies ({ms['peak_max_MB']} MB, line 1.25), VmHWM "
        f"{ms['hwm_copies']:.2f} (gap {hwm_gap:.2f}) -> {verdict(ok)} on these lines; time "
        f"{t300:.2f} s = {t300 / D4_YES:.2f} x fit: D4-yes line {D4_YES} "
        f"{verdict(t300 <= D4_YES)}, current line {D4_NO} {verdict(t300 <= D4_NO)}"
        f" ({t300 / D4_NO:.2f} x the line)"
    )
    s, ms, last = cell("n100000_p100_f10_k2_nc_cl2000")
    ok = s["warm_median_s"] <= 60 and ms["peak_copies"] <= 1.25 and ms["peak_max_MB"] <= GB
    rows.append(
        f"A5 time {s['warm_median_s']:.2f} s (line 60); peak {ms['peak_copies']:.2f} copies "
        f"({ms['peak_max_MB']} MB, line 1.25); refusal {last['refusal']} -> {verdict(ok)}"
    )
    return rows


def judge_b():
    t, _ = blocks("B")
    rows = []
    for pk, line in (("n100000_p300_f10_k2_lbfgs", 0.25), ("n100000_p100_f10_k2_lbfgs", 8.0)):
        tm, th = (get(t, c, pk, "timing")["summary"] for c in ("main", "head"))
        mm, mh = (get(t, c, pk, "memory") for c in ("main", "head"))
        keys = {r["refusal"] for c in ("main", "head") for kind in ("timing", "memory")
                for r in get(t, c, pk, kind)["calls"]}
        digests = set(tm["digests"]) | set(th["digests"]) | set(mm["summary"]["digests"]) | set(
            mh["summary"]["digests"]
        )
        ok = (
            mh["summary"]["peak_copies"] <= line
            and mh["summary"]["peak_max_MB"] <= GB
            and th["warm_median_s"] <= tm["warm_median_s"]
            and len(keys) == 1
            and len(digests) == 1
        )
        rows.append(
            f"B1 {pk}: time head {th['warm_median_s']:.2f} s, main {tm['warm_median_s']:.2f} s; "
            f"peak head {mh['summary']['peak_copies']:.2f} copies ({mh['summary']['peak_max_MB']}"
            f" MB, line {line}), main {mm['summary']['peak_copies']:.2f} "
            f"({mm['summary']['peak_max_MB']} MB); keys {sorted(map(str, keys))}; digests "
            f"{len(digests)} distinct -> {verdict(ok)}"
        )
    return rows


def relative(a, b):
    if a is None or b is None:
        return 0.0 if a is None and b is None else math.inf
    return abs(a - b) / max(abs(b), 1e-300)


def judge_c(group="C", pairs=None):
    t, kappa = blocks(group)
    if (HERE / f"gate{group}k.out").exists():  # kappa as _stacks computes it (see README)
        kappa.update(blocks(f"{group}k")[1])
    rows = []
    seen = []
    for (commit, mode, pk, kind, key), value in t.items():
        if commit == "main" and kind == "timing":
            seen.append((pk, key))
    for pk, key in seen:
        main = get(t, "main", pk[:-4], "timing", key)
        head = get(t, "head", pk[:-4], "timing", key)
        calls = main["calls"] + head["calls"]
        keys = {c["refusal"] for c in calls}
        texts = {c["text"] for c in calls}
        worst = max(relative(h[v], main["calls"][0][v]) for h in calls for v in VALUES)
        k = kappa.get(pk)
        tm, th = main["summary"]["warm_median_s"], head["summary"]["warm_median_s"]
        time_ok = th <= tm or (th < 0.5 and tm < 0.5)
        kappa_ok = pk.startswith("c7_") or (k is not None and k <= 1e4)
        ok = len(keys) == 1 and len(texts) == 1 and worst <= 1e-10 and time_ok and kappa_ok
        rows.append(
            f"{pk[:-4]} {key or 'ate'}: key {sorted(map(str, keys))} texts {len(texts)} distinct; "
            f"worst {worst:.1e}; kappa {k if k is None else f'{k:.3g}'}; time head {th:.3f} s, "
            f"main {tm:.3f} s -> {verdict(ok)}"
        )
    return rows


def judge_cs():
    t, kappa = blocks("Cs")
    rows = []
    for cf in ("cf0", "cf1"):
        for key in ("ate", "att"):
            base = get(t, "head", f"scaled_1_{cf}", "timing", key)["calls"][0]["nu2_correction"]
            for s in ("3e4", "6e4"):
                pk = f"scaled_{s}_{cf}"
                head = get(t, "head", pk, "timing", key)["calls"]
                main = get(t, "main", pk, "timing", key)["calls"]
                drift = max(abs(c["nu2_correction"] / base - 1.0) for c in head)
                main_drift = abs(main[0]["nu2_correction"] / base - 1.0)
                k = kappa[pk + ".pkl"]
                ok = drift <= 1e-10 and 1e4 < k <= 1e10
                rows.append(
                    f"C-scaled {cf} {key} s={s}: head drift {drift:.1e} (line 1e-10), main drift "
                    f"{main_drift:.1e}; kappa {k:.3g} -> {verdict(ok)}"
                )
    return rows


def judge_d():
    t, _ = blocks("D")
    a, _ = blocks("A")
    rows = []
    for name, pk in (("A1", "n100000_p100_f10_k2_nc"), ("A2", "n100000_p100_f10_k3_nc"),
                     ("A4", "n100000_p300_f10_k2_nc")):
        four = get(t, "head", pk, "timing")["summary"]
        one = get(a, "head", pk, "timing")["summary"]
        rows.append(
            f"D {name} 4 threads {four['warm_median_s']:.2f} s ({four['warm_s']}), "
            f"{four['warm_median_s'] / one['warm_median_s']:.2f} of one thread; blas {four['blas']}"
        )
    return rows


JUDGES = {"A": judge_a, "B": judge_b, "C": judge_c, "Cs": judge_cs, "D": judge_d}

if __name__ == "__main__":
    for group in sys.argv[1:] or list(JUDGES):
        for row in JUDGES[group]():
            print(row)
