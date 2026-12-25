"""Refit a random sample of a finished S-l2 or S-l3 property run's keys and judge them again.

    PYTHONPATH=src:. python refit_sample.py {s-l2,s-l3} RUN GATES --output DIR [--keys 12] [--jobs 4] [--fitted]

Run it from a cleverly-tmle checkout at the study's declared commit, on a machine that ran none of
the keys. The sample is drawn from the sorted names of the declared keys with the seed below; with
`--fitted` only from keys that have a configuration to run (603 of S-l3's 1,231 have none). A sampled key the
run has not finished is reported and left out, so a second call completes the check. The fits come from the
study's `key_rows`; everything after them is computed here from the per-draw rows, without the
study's moments or decision code: each statistic from the draws themselves, lost draws by appending
the unfavourable points, and the ratios' standard errors from per-draw influence values. The gates,
the looks and the fits open at each look are the run's.

It writes `cells.csv` (one row per gated cell and look: the stored and the recomputed statistics and
decision) and prints the largest difference and every changed decision.
"""

import argparse
import json
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta, norm

SEED = 20261224
LOOKS = (1000, 2000, 3000, 5000, 8000)
POS, CTL = "t_reference", "iid_t_control"


def specs():
    from tests.studies import few_cluster_longitudinal_designs as designs
    from tests.studies import few_cluster_longitudinal_msm as msm

    return {"s-l2": designs.S_L2, "s-l3": msm.S_L3}


def ratio_ends(top, bottom_error, bottom_mean, z):
    """log ratio +- z se, with the se from per-draw influence values of the log ratio."""
    n = len(top)
    value = math.log(top.mean())
    influence = top / top.mean() - 1
    if bottom_error is not None:
        d = bottom_error - bottom_error.mean()
        value -= 0.5 * math.log((d**2).sum() / (n - 1))
        influence = influence - 0.5 * ((d**2) / (d**2).mean() - 1)
    else:
        value -= math.log(bottom_mean.mean())
        influence = influence - (bottom_mean / bottom_mean.mean() - 1)
    half = z * math.sqrt((influence**2).mean() / n)
    return tuple(math.exp(v) if v < 700 else math.inf for v in (value, value - half, value + half))


def exact(hits, n, z):
    a = norm.sf(z)
    low = 0.0 if hits == 0 else beta.ppf(a, hits, n - hits + 1)
    high = 1.0 if hits == n else beta.isf(a, hits + 1, n - hits)
    return low, high


def judge(d, look, lost, licensed, heavy):
    """One cell at one look from its kept draws `d`."""
    final = look == LOOKS[-1]
    zp, zf = (2.584 if final else 3.89), 3.29
    e = (d["estimate"] - d["truth"]).to_numpy(float)
    ok = np.isfinite(e)
    sp, sc = d["se_pos"].to_numpy(float), d["se_ctl"].to_numpy(float)
    shown = (d["w_pos"].to_numpy(float) == 0) & np.isfinite(sp) & (sp > 0)
    both = shown & (d["w_ctl"].to_numpy(float) == 0) & np.isfinite(sc) & (sc > 0)
    ctl = (d["w_ctl"].to_numpy(float) == 0) & np.isfinite(sc) & (sc > 0)
    hits = int(d["hit"].sum())
    out = {"G1_point": hits / look, "G1_pass_bound": exact(hits, look, zp)[0]}
    x = e[ok]
    sd, n = x.std(ddof=1), len(x)
    out["G2-_point"] = out["G2+_point"] = x.mean() / sd
    out["G2-_pass_bound"] = (x.mean() - zp * sd / math.sqrt(n)) / sd
    out["G2+_pass_bound"] = (x.mean() + zp * sd / math.sqrt(n)) / sd
    c2 = ratio_ends(sp[shown], e[shown], None, zp)
    c1 = ratio_ends(sc[both], None, sp[both], zp)
    out |= {"C2_point": c2[0], "C2_pass_bound": c2[2], "C1_point": c1[0], "C1_pass_bound": c1[2]}
    s = sp[shown] - sp[shown].mean()
    kurt = (s**4).mean() / (s**2).mean() ** 2
    out |= {"se_kurtosis": kurt, "lost_fail_bound": exact(lost, look, zf)[0]}
    out["lost_pass_bound"] = exact(lost, look, zp if not final else 3.89)[1]
    # The least favourable readings with the lost draws put back at the surviving extremes.
    low, high, up1, up2 = out["G2-_pass_bound"], out["G2+_pass_bound"], c1[2], c2[2]
    if lost:
        m = n + lost
        for j in range(lost + 1):
            y = np.concatenate([x, np.full(j, x.min()), np.full(lost - j, x.max())])
            half = zp * y.std(ddof=1) / math.sqrt(m)
            low, high = min(low, (y.mean() - half) / sd), max(high, (y.mean() + half) / sd)
        up1 = up2 = -math.inf
        for v in (x.min(), x.max(), x.mean()):
            for s_ in (sp[shown].min(), sp[shown].max()):
                add = np.full(lost, s_)
                up2 = max(up2, ratio_ends(np.r_[sp[shown], add],
                                          np.r_[e[shown], np.full(lost, v)], None, zp)[2])
                up1 = max(up1, ratio_ends(np.r_[sc[both], np.full(lost, sc[ctl].max())], None,
                                          np.r_[sp[both], add], zp)[2])
    clear = (out["G1_pass_bound"] >= 0.9 and low >= -0.25 and high <= 0.25 and up2 <= 1.2
             and (not licensed or up1 < 0.8))
    if final:
        room = ok.all() and lost <= look // 100
    else:
        room = ok.all() and out["lost_pass_bound"] <= 0.01 and not (heavy or kurt > 20)
    if clear and room:
        return "pass", out
    if final:
        return "fail", out
    if look < 3000:
        return "open", out
    f2, f1 = ratio_ends(sp[shown], e[shown], None, zf)[1], ratio_ends(sc[both], None, sp[both], zf)[1]
    half = zf / math.sqrt(n)
    red = (not ok.all() or out["lost_fail_bound"] > 0.01 or exact(hits, look, zf)[1] < 0.9
           or x.mean() / sd + half < -0.25 or x.mean() / sd - half > 0.25 or f2 > 1.2
           or (licensed and f1 >= 0.8))
    return ("fail" if red else "open"), out


def slim(rows):
    """The two gated arms side by side, one row per cell and draw."""
    stems = rows["cell"].str.rsplit("__", n=1)
    rows = rows.assign(stem=stems.str[0], arm=stems.str[1])
    a = rows[rows["arm"] == POS].set_index(["stem", "replicate"])
    b = rows[rows["arm"] == CTL].set_index(["stem", "replicate"]).reindex(a.index)
    return pd.DataFrame({
        "estimate": a["estimate"], "truth": a["truth"], "hit": a["covered"].astype(float),
        "se_pos": a["std_error"], "w_pos": a["withheld"].astype(float),
        "se_ctl": b["std_error"], "w_ctl": b["withheld"].astype(float),
    }).reset_index()


def one(task):
    study, run, gates_path, label, output = task
    from tests.studies import few_cluster_longitudinal_designs as designs
    from tests.studies import few_cluster_longitudinal_looks as looks

    done = Path(output) / f"{label}.csv"
    if done.exists():
        return label
    spec = specs()[study]
    gates = looks.gates_of(pd.read_csv(gates_path), spec)
    head, sizes, j = label.rsplit("__", 2)
    key = (head, sizes, int(j[1:]))
    state = json.loads((Path(run) / label / "looks-state.json").read_text())
    stored = pd.read_csv(Path(run) / label / "property-looks.csv")
    exclude = looks.excluded(key, spec, gates)
    stems = looks.stems_by_fit(key, spec, gates)
    kept, gone, out = [], [], []
    for index, fits in enumerate(state["fits"]):
        first = 0 if index == 0 else LOOKS[index - 1]
        for start in range(first, LOOKS[index], 1000):  # held a thousand draws at a time
            rows = designs.key_rows(
                key, stream=looks.stream_of(key), first=start, replicates=start + 1000,
                fits=tuple(fits), requested=start + 1000, spec=spec, exclude=exclude,
                checkpoint=Path(output) / "scratch" / label / f"{start:06d}")
            gone += rows.attrs["lost"]
            rows.attrs = {}
            kept.append(slim(rows))
        whole = pd.concat(kept).groupby("stem")
        for fit in fits:
            for cell in stems[fit]:
                mine = stored[(stored["cell"] == cell) & (stored["look"] == LOOKS[index])]
                if mine.empty:  # decided at an earlier look
                    continue
                lost = sum(r["fit"] == fit and (not r["estimand"] or looks.stem_of(
                    fit, key[0], r["estimand"], key[1], key[2]) == cell) for r in gone)
                gate = gates(cell)
                d = whole.get_group(cell)
                assert len(d) + lost == LOOKS[index]
                said, stats = judge(d, LOOKS[index], lost, gate.licensed, gate.heavy)
                row = {"cell": cell, "look": LOOKS[index], "lost": lost,
                       "lost_stored": int(mine["lost"].iloc[0]),
                       "decision_stored": mine["decision"].iloc[0], "decision": said}
                for name, value in stats.items():
                    row[f"{name}_stored"], row[name] = float(mine[name].iloc[0]), value
                out.append(row)
    pd.DataFrame(out).to_csv(done, index=False)
    return label


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("study", choices=["s-l2", "s-l3"])
    parser.add_argument("run", type=Path)
    parser.add_argument("gates", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--keys", type=int, default=12)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--fitted", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    from tests.studies import few_cluster_longitudinal_designs as designs
    from tests.studies import few_cluster_longitudinal_looks as looks

    spec, table = specs()[args.study], pd.read_csv(args.gates)
    gates = looks.gates_of(table, spec)
    names = sorted(
        designs.key_label(key) for key in looks.property_keys(spec, table)
        if not args.fitted or any(looks.holding(looks.stems_by_fit(key, spec, gates), gates)))
    sample = np.random.default_rng(SEED).choice(names, size=args.keys, replace=False)
    print("sample of", len(names), "keys:", *sample, sep="\n  ", flush=True)
    late = [k for k in sample if not (args.run / k / "done").exists()]
    print("not finished in the run:", *(late or ["none"]), flush=True)
    sample = [k for k in sample if k not in late]
    tasks = [(args.study, args.run, args.gates, str(k), args.output) for k in sample]
    with ProcessPoolExecutor(args.jobs) as pool:
        for label in pool.map(one, tasks):
            print("done", label, flush=True)
    # A key whose every gated cell is deferred fits nothing and reads no cell.
    read = [k for k in sample if (args.output / f"{k}.csv").stat().st_size > 1]
    print("fitted nothing in the run:", *(sorted(set(sample) - set(read)) or ["none"]))
    cells = pd.concat([pd.read_csv(args.output / f"{k}.csv").assign(key=k) for k in read])
    cells.to_csv(args.output / "cells.csv", index=False)
    print(len(cells), "readings;", (cells["lost"] != cells["lost_stored"]).sum(), "lost counts differ")
    print((cells["decision"] != cells["decision_stored"]).sum(), "decisions differ")
    print(cells.loc[cells["decision"] != cells["decision_stored"]].to_string())
    for name in [c.removesuffix("_stored") for c in cells if c.endswith("_stored")]:
        if name not in ("decision", "lost"):
            gap = (cells[name] - cells[f"{name}_stored"]).abs() / cells[f"{name}_stored"].abs().clip(1e-3)
            print(f"{name}: largest relative difference {gap.max():.2e}")


if __name__ == "__main__":
    main()
