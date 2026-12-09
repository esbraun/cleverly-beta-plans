"""Shared loader for the rev 5 offline readings of D3 phase A (EXPLORATORY: data already viewed).

Reads the concatenated per-replicate units (default /tmp/f5_units.pkl, built from
d3/result/units/9c733212db_a8e33bfe54/<cell>/*.csv.gz) and attaches, per estimand, the bounding
arm's Kish count and variance-share count vs = (sum h^2)^2 / sum h^4 on the fitted, bounded g_n,
and the same on the true g (t_ prefix). Bootstrap-pilot rows and errored rows are dropped.
"""
from __future__ import annotations

import glob
import os

import numpy as np
import pandas as pd

UNITS = "/home/user/cleverly-beta-plans/rows/X151/fixes/F5/d3/result/units/9c733212db_a8e33bfe54"
PKL = os.environ.get("F5_UNITS_PKL", "/tmp/f5_units.pkl")
Z = 1.959963984540054

ARM = {"ey1": "a1", "ey[1.0]": "a1", "ey0": "a0", "ey[0.0]": "a0", "ey[2.0]": "a2", "att": "att"}
PAIR = {"ate": ("a0", "a1"), "ate[1.0 vs 0.0]": ("a0", "a1"), "ate[2.0 vs 0.0]": ("a0", "a2")}


def load() -> pd.DataFrame:
    if os.path.exists(PKL):
        df = pd.read_pickle(PKL)
    else:
        df = pd.concat(
            [pd.read_csv(p) for p in sorted(glob.glob(f"{UNITS}/*/*.csv.gz"))], ignore_index=True
        )
    df = df[df.boot_se.isna() & df.err.isna()].copy()
    for pre in ("kish", "vs", "t_kish", "t_vs", "bs"):
        out = np.full(len(df), np.nan)
        for est, arm in ARM.items():
            m = (df.est == est).to_numpy()
            out[m] = df.loc[m, f"{pre}_{arm}"].to_numpy()
        for est, (a, b) in PAIR.items():
            m = (df.est == est).to_numpy()
            if pre == "bs":
                out[m] = np.maximum(df.loc[m, f"{pre}_{a}"], df.loc[m, f"{pre}_{b}"])
            else:
                out[m] = np.minimum(df.loc[m, f"{pre}_{a}"], df.loc[m, f"{pre}_{b}"])
        df[f"c_{pre}"] = out
    df["e"] = df.psi - df.truth
    df["family"] = df.cell.str.replace(r"_.*|[0-9.]+$", "", regex=True)
    df.loc[df.cell.str.startswith("ATT"), "family"] = "ATTladder"
    df.loc[df.cell.str.startswith("SATT"), "family"] = "mirror"
    df.loc[df.cell.str.startswith("W"), "family"] = "weighted"
    df.loc[df.cell.str.startswith("A3"), "family"] = "3arm"
    df.loc[df.cell.isin(["ct_equal100", "iid_equal100"]), "family"] = "control"
    df["grp"] = np.where(df.est.str.startswith("ate"), "contrast",
                         np.where(df.est == "att", "att", "armmean"))
    return df


def covered(e: np.ndarray, se: np.ndarray, q: float | np.ndarray = Z) -> np.ndarray:
    return np.abs(e) <= q * se
