"""Read the J pilot parquet files into the design test's PILOT dicts and apply the declared rules.

    python X11-J-sizing.py <pilot dir> [<probe dir>]

Run from the cleverly worktree with PYTHONPATH=src:. . The probe directory, when given, holds the
learned cell of label 20270823; the learned counts are then the larger of the first pilot's and the
pooled 8,000 draws' (the probe rule of reviews/x11/X11-J-study-design.md).
"""

import sys

import numpy as np
import pandas as pd

from tests.studies import _learned_rule_intermediate_law as law
from tests.studies import mtp_study_tools as tools
from tests.unit import test_learned_rule_intermediate_design as design

CRIT = law.CRITICAL
N = 2_000


def reading(at: pd.DataFrame, cell: str) -> dict:
    error = (at["estimate"] - at["truth"]).to_numpy(float)
    se = at["se"].to_numpy(float)
    sd = float(np.std(error, ddof=1))
    out = {
        "ratio": float(np.mean(se) / sd),
        "bias": float(np.mean(error) / sd),
        "coverage": float(np.mean(np.abs(error) <= CRIT * se)),
    }
    z = float(at["z"].iloc[0])
    bound = law.level_limit(z)["known_bound" if cell == "known" else "bound"]
    noise = np.random.default_rng(1).standard_normal(error.size) * bound / np.sqrt(N)
    noisy = error + noise
    controls = {
        "shrunken": (out["ratio"] * 0.8, float(np.mean(np.abs(error) <= CRIT * 0.8 * se))),
        "noise": (
            float(np.mean(se) / np.std(noisy, ddof=1)),
            float(np.mean(np.abs(noisy) <= CRIT * se)),
        ),
    }
    if cell == "learned":
        dropped = at["dropped_se"].to_numpy(float)
        controls["term_dropped"] = (
            float(np.mean(dropped) / sd),
            float(np.mean(np.abs(error) <= CRIT * dropped)),
        )
    untargeted = (at["untargeted"] - at["truth"]).to_numpy(float)
    necessity = {
        "targeted": out["bias"],
        "untargeted": float(np.mean(untargeted) / np.std(untargeted, ddof=1)),
        "displacement": float(np.mean(untargeted - error) / sd),
    }
    return out, controls, necessity


def load(path: str, cell: str) -> pd.DataFrame:
    rows = pd.read_parquet(f"{path}/{cell}.parquet")
    bad = rows["error"].astype(bool)
    print(f"{path}/{cell}: draws {rows['i'].nunique()}, errors {int(bad.sum()) // 2}, "
          f"solver {int(rows.loc[~bad, 'solver'].sum()) // 2}, "
          f"rows ok {bool((rows.loc[~bad, 'rows_checked'] == N).all())}, "
          f"sec {rows.loc[~bad, 'seconds'].mean():.3f}")
    return rows.loc[~bad]


def readings(frames: dict[str, pd.DataFrame]):
    pilot, controls, necessity = {}, {}, {}
    for cell, rows in frames.items():
        for z in law.LEVELS:
            r, c, nec = reading(rows.loc[rows["z"] == z], cell)
            label = f"{cell}_z{int(z)}"
            if cell == "drop_w1":
                necessity[label] = nec
            else:
                pilot[label] = r
                controls[label] = c
    return pilot, controls, necessity


def counts(pilot, necessity, draws):
    design.PILOT_NECESSITY.clear()
    design.PILOT_NECESSITY.update(necessity)
    out = {}
    for name, fn in [
        ("primary", lambda r: design.primary_pass(r, pilot, draws)),
        ("learned", lambda r: design.draw_pass(("learned_z0", "learned_z1"), r, pilot, draws)),
        ("known", lambda r: design.draw_pass(("known_z0", "known_z1"), r, pilot, draws)),
        ("necessity", design.necessity_pass if necessity else None),
    ]:
        if fn is None or (name == "known" and "known_z0" not in pilot):
            continue
        target = 0.975 if name in ("learned", "known") else tools.FAMILY_TARGET
        try:
            out[name] = design._smallest(fn, target)
        except AssertionError:
            out[name] = None
    for cell in ("learned", "known"):
        labels = [f"{cell}_z0", f"{cell}_z1"]
        if labels[0] in pilot:
            ratios = [pilot[l]["ratio"] for l in labels]
            out[f"{cell}_pooled"] = tools.replicates_from_pilot(ratios, draws)
            out[f"{cell}_per_arm"] = tools.per_arm_replicates(ratios, draws)
    return out


if __name__ == "__main__":
    first = {cell: load(sys.argv[1], cell) for cell in ("learned", "known", "drop_w1")}
    p, c, nec = readings(first)
    print("PILOT =", p)
    print("PILOT_CONTROLS =", c)
    print("PILOT_NECESSITY =", nec)
    print("counts (first pilot):", counts(p, nec, 4_000))
    if len(sys.argv) > 2:
        probe = load(sys.argv[2], "learned")
        pooled = pd.concat([first["learned"], probe.assign(i=probe["i"] + 4_000)])
        pp, pc, _ = readings({"learned": pooled})
        print("POOLED =", pp)
        print("POOLED_CONTROLS =", pc)
        print("counts (pooled 8,000):", counts(pp, {}, 8_000))
        pr, _, _ = readings({"learned": probe})
        print("PROBE =", pr)
