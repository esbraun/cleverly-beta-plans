"""X151-F5 D7: the ATT/ATC floor selection, written before the run (declaration.md).

  python d7_select.py select [--units DIR] [--smoke KEY]

The unit files are read from DIR/<key>/ (DIR defaults to result/units/ beside this file). Without
--smoke the key is "<RUN[:10]>_<cleverly[:10]>", RUN read from runner-brief.md. Every declared unit
must be present, no other unit file may be, no (cell, rep, estimand) may repeat, every row must
carry the pinned commits and the run's seed name, and no row may carry a parity violation
(d7.py). --smoke KEY reads a partial smoke key and checks none of that; its output is not a
selection.

The readings (declaration.md "Rules"), on the ATT/ATC of the gated cells (d7cells.GATED):

- Supported at a candidate F_att: an unerrored fit whose label at that candidate (`lab_<F_att>`,
  the library's own) is not the sparse-arm status, and that no withheld status outranks. Covered:
  the truth inside the shipped corrected interval [lo, hi], identical at every candidate (d7.py
  checks it). A supported fit without an interval counts as not covered. The supported share of
  the gated ATT/ATC rows is reported per candidate.
- Rule 1' (E4, per cell): per gated cell-estimand the bands [F_att, 2F_att), [2F_att, 4F_att),
  [4F_att, inf) and [F_att, 4F_att/3) on c_lab; each band of >= 200 supported fits gives
  binom.cdf(x, n, 0.935); Holm at 0.01 over every band of the candidate.
- Rule 2' (E4, pooled): the gated cells' supported fits pooled per band, merged top-down under 1000;
  Holm at 0.01 over binom.cdf(x, n, POOL_NULL) of every merged band, and every merged band's CP99
  lower end >= 0.92. POOL_NULL is 0.945, Eric's choice of the pooled bar (2026-12-10, 17:53Z;
  declaration.md, "Rules"). `--pool-null` refuses any other value unless `--smoke` is given.
- Selection (monotone): the smallest candidate of d7cells.CANDIDATES that passes together with
  every larger candidate. No such candidate is rule 6' (a decision for Eric; the provisional 40
  stays and the ATT/ATC below the floor stays unclaimed).
- Validity (the JSON's `valid`, with `invalid_reasons`; an invalid verdict selects nothing):
  `raw`, the uncorrected interval [lo_raw, hi_raw] read through the same rules at the selected
  candidate (at the provisional 40 under rule 6'), must fail, since it is the negative control
  that shows the rules can see a known undercoverage; no in-sample flag (below) may fire; and at
  most 0.005 of the gated ATT/ATC rows may carry an error or, unoutranked, lack an interval (the
  error flag). The label parity, c_lab < F_att exactly where the label is set except where
  another status outranks it (counted, d7.py), is checked per row by d7.py. The controls are
  stored in the JSON.
- Rule 4' (filing, reporting only): every gated and reported cell-estimand, whole cell and per
  band at the selected candidate, binom.cdf(x, n, FILE_NULL = 0.95), one Holm family at 0.05. Filed rows go to
  the X151 findings, as in the registered study.
- Reported, never gated: SATT0.01_3 (X151-F16); the in-sample ATT at F_is (bands [F_is, 2F_is),
  [2F_is, inf); a band of >= 200 fits whose CP99 lower end is under 0.92 is flagged for rule 6');
  the clustered controls (the clustered ATT is experimental, X151-F4).
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy.stats import beta, binom

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import d7cells as C

CLEVERLY_COMMIT = "17bbd63c2be637550b2496021972c181e866dbc5"  # d7.CLEVERLY_COMMIT (no library import here)
SEED_NAME = "x151-f5-d7"
ALPHA, ALPHA_FILE = 0.01, 0.05
BAND_MIN, POOL_MIN = 200, 1000
TAU, CP_BAR = 0.935, 0.92
POOL_NULL = 0.945  # rule 2' null: Eric's choice, non-inferiority to 0.95 within 0.005 (declaration.md)
FILE_NULL = 0.95  # rule 4' null (the registered study's bar)
ERR_MAX = 0.005  # the error flag: the largest share of gated rows with an error or no interval
BANDS = ("[F,2F)", "[2F,4F)", "[4F,inf)")
NEAR = "[F,4F/3)"
TREATED = C.TREATED


# ------------------------------------------------------------------------------- statistics
def cp_lo(x, n):
    return float(beta.ppf(0.005, x, n - x + 1)) if x > 0 else 0.0


def holm(pvals, alpha=ALPHA):
    """Indices Holm's step-down procedure rejects at family-wise level alpha."""
    p = np.asarray(pvals, float)
    m = p.size
    rej = []
    for i, j in enumerate(np.argsort(p, kind="stable")):
        if p[j] <= alpha / (m - i):
            rej.append(int(j))
        else:
            break
    return rej


def band_masks(c_lab, F):
    return {
        "[F,2F)": (c_lab >= F) & (c_lab < 2 * F),
        "[2F,4F)": (c_lab >= 2 * F) & (c_lab < 4 * F),
        "[4F,inf)": c_lab >= 4 * F,
        NEAR: (c_lab >= F) & (c_lab < 4 * F / 3),
    }


# ------------------------------------------------------------------------------- the rules
def judge(data, F, pool_null=POOL_NULL):
    """Rules 1' and 2' at candidate F.

    data: {(cell, est): (c_lab, covered, supported)} over the gated cells, numpy arrays of one
    length per key; `supported` is the candidate's own label reading (unerrored, not labelled)."""
    tests, bandrows = [], []
    pooled = {bd: [0, 0] for bd in BANDS}
    for key, (c_lab, cov, sup) in sorted(data.items()):
        for bd, m in band_masks(c_lab, F).items():
            m = m & sup
            n = int(m.sum())
            x = int(cov[m].sum())
            if bd in pooled:
                pooled[bd][0] += x
                pooled[bd][1] += n
            row = {
                "cell": key[0],
                "est": key[1],
                "band": bd,
                "x": x,
                "n": n,
                "point": x / n if n else float("nan"),
                "tested": n >= BAND_MIN,
            }
            if n >= BAND_MIN:
                row["p"] = float(binom.cdf(x, n, TAU))
                tests.append((row["p"], key, bd))
            bandrows.append(row)
    rej1 = [tests[j] for j in holm([t[0] for t in tests])] if tests else []
    merged, carry = [], None
    for bd in reversed(BANDS):  # top band first
        x, n = pooled[bd]
        names = [bd]
        if carry is not None:
            x += carry[0]
            n += carry[1]
            names = [bd] + carry[2]
        if n < POOL_MIN:
            carry = (x, n, names)
        else:
            merged.append([x, n, names])
            carry = None
    if carry is not None and merged:
        merged[-1][0] += carry[0]
        merged[-1][1] += carry[1]
        merged[-1][2] += carry[2]
    pool, fam, cp_fail = [], [], False
    for x, n, names in merged:
        lo = cp_lo(x, n)
        pool.append(
            {
                "bands": names,
                "x": x,
                "n": n,
                "point": x / n,
                "cp_lo": lo,
                "p": float(binom.cdf(x, n, pool_null)),
            }
        )
        fam.append(pool[-1]["p"])
        cp_fail |= lo < CP_BAR
    rej2 = [pool[j]["bands"] for j in holm(fam)] if fam else []
    unresolved = not merged
    fail = bool(rej1) or bool(rej2) or cp_fail
    return {
        "F": F,
        "m": len(tests),
        "min_p": min(t[0] for t in tests) if tests else None,
        "rule1_rejected": [(k[0], k[1], bd, p) for p, k, bd in rej1],
        "rule2": pool,
        "rule2_rejected": rej2,
        "cp_fail": cp_fail,
        "bands": bandrows,
        "outcome": "fail" if fail else "unresolved" if unresolved else "pass",
    }


def select(by_candidate):
    """The smallest candidate that passes with every larger one; None is rule 6'."""
    sel = None
    for F in reversed(C.CANDIDATES):
        if by_candidate[F]["outcome"] != "pass":
            break
        sel = F
    return sel


def file_rows(frame, F):
    """Rule 4': whole cell and per band at F, every cell-estimand, Holm at 0.05 against 0.95.

    The fits read are the supported ones at F (an in-sample fit's label reads F_is, which every
    candidate is under)."""
    rows = []
    for (cell, est), g in frame.groupby(["cell", "est"]):
        floor = F if C.BY_NAME[cell]["cross_fit"] else C.F_IS
        c_lab, cov = g["c_lab"].to_numpy(float), g["cov"].to_numpy(bool)
        ok = supported(g, F)
        parts = {"whole": ok}
        parts.update({bd: m & ok for bd, m in band_masks(c_lab, floor).items()})
        for bd, m in parts.items():
            n = int(m.sum())
            if n:
                x = int(cov[m].sum())
                rows.append(
                    {
                        "cell": cell,
                        "est": est,
                        "band": bd,
                        "x": x,
                        "n": n,
                        "point": x / n,
                        "cp_lo": cp_lo(x, n),
                        "p": float(binom.cdf(x, n, FILE_NULL)),
                    }
                )
    for j in holm([r["p"] for r in rows], ALPHA_FILE):
        rows[j]["filed"] = True
    return rows


# ------------------------------------------------------------------------------- the units
def pin():
    with open(os.path.join(HERE, "runner-brief.md")) as fh:
        text = fh.read()
    m = re.search(r"^RUN=([0-9a-f]{40}|unset)$", text, re.MULTILINE)
    if not m or m.group(1) == "unset":
        raise SystemExit(
            "RUN is unset in runner-brief.md: no selection before the run is pinned"
        )
    return m.group(1)


def load(units_dir, smoke):
    if smoke:
        key = smoke
    else:
        key = f"{pin()[:10]}_{CLEVERLY_COMMIT[:10]}"
    root = os.path.join(units_dir, key)
    files = sorted(glob.glob(os.path.join(root, "*", "*.csv.gz")))
    if not files:
        raise SystemExit(f"no unit files under {root}")
    if not smoke:
        want = {
            os.path.join(
                root, c["name"], f"{a:05d}-{min(c['R'], a + c['unit']):05d}.csv.gz"
            )
            for c in C.CELLS
            for a in range(0, c["R"], c["unit"])
        }
        if set(files) != want:
            raise SystemExit(
                f"unit set differs: missing {len(want - set(files))}, extra {len(set(files) - want)}"
            )
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df = df[df["est"].isin(TREATED)].copy()
    if not smoke:
        if df.duplicated(["cell", "rep", "est"]).any():
            raise SystemExit("a (cell, rep, estimand) repeats")
        bad = (
            (df["plans_commit"] != pin())
            | (df["cleverly_commit"] != CLEVERLY_COMMIT)
            | (df["seed_name"] != SEED_NAME)
        )
        if bad.any():
            raise SystemExit(f"{int(bad.sum())} rows carry another commit or seed")
        if df["viol"].fillna("").astype(str).str.len().gt(0).any():
            raise SystemExit("a row carries a parity violation")
    df["ok"] = df["err"].isna()
    df["has_ci"] = df["lo"].notna() & df["hi"].notna()
    # a missing interval is not covered (a comparison with NaN is False)
    df["cov"] = df["ok"] & (df["lo"] <= df["truth"]) & (df["truth"] <= df["hi"])
    df["cov_raw"] = (
        df["ok"] & (df["lo_raw"] <= df["truth"]) & (df["truth"] <= df["hi_raw"])
    )
    return key, df


def supported(g, F):
    """Unerrored, labelled-known and not the sparse-arm status at F, and not outranked."""
    lab = f"lab_{int(F)}"
    return (
        g["ok"].to_numpy()
        & (g[lab].fillna(1).to_numpy() == 0)
        & (g["outranked"].fillna(1).to_numpy() == 0)
    )


def error_rate(df):
    """The error flag's share: gated ATT/ATC rows with an error, or unoutranked without an interval."""
    g = df[df["cell"].isin(C.GATED)]
    bad = ~g["ok"] | (~g["has_ci"] & (g["outranked"].fillna(1) == 0))
    return float(bad.mean()) if len(g) else float("nan")


def gated_data(df, F, covcol="cov"):
    out = {}
    for (cell, est), g in df[df["cell"].isin(C.GATED)].groupby(["cell", "est"]):
        sup = supported(g, F)
        out[(cell, est)] = (g["c_lab"].to_numpy(float), g[covcol].to_numpy(bool), sup)
    return out


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("select",))
    p.add_argument("--units", default=os.path.join(HERE, "result", "units"))
    p.add_argument("--smoke")
    p.add_argument("--pool-null", type=float, default=POOL_NULL)
    a = p.parse_args(argv)
    if a.pool_null != POOL_NULL and not a.smoke:
        p.error(
            f"--pool-null {a.pool_null} is not the declared {POOL_NULL}; only a --smoke read may vary it"
        )
    key, df = load(a.units, a.smoke)
    gated = df[df["cell"].isin(C.GATED)]
    err = error_rate(df)
    print(
        f"key {key}: {len(df)} ATT/ATC rows, {int((~df['ok']).sum())} errored, "
        f"{int((~df['has_ci']).sum())} without an interval; error flag share {err:.4f} "
        f"(at most {ERR_MAX})"
    )
    res = {F: judge(gated_data(df, F), F, a.pool_null) for F in C.CANDIDATES}
    share = {
        F: float(supported(gated, F).mean()) if len(gated) else float("nan")
        for F in C.CANDIDATES
    }
    for F, r in res.items():
        print(
            f"F_att {F:g}: {r['outcome']}; supported share {share[F]:.3f}; rule 1' "
            f"{len(r['rule1_rejected'])} of {r['m']} rejected (min p {r['min_p']}); rule 2' "
            f"rejected {r['rule2_rejected']} cp_fail {r['cp_fail']}"
        )
        for b in r["rule2"]:
            print(
                f"    pooled {'+'.join(b['bands'])}: {b['x']}/{b['n']} = {b['point']:.4f} "
                f"CP99 lo {b['cp_lo']:.4f} p {b['p']:.3g}"
            )
        for k in r["rule1_rejected"]:
            print(f"    rule 1' rejects {k}")
    sel = select(res)
    at = sel if sel is not None else C.ATT_PROVISIONAL
    raw = judge(gated_data(df, at, "cov_raw"), at, a.pool_null)
    print(f"control raw at {at:g}: {raw['outcome']} (must be fail)")
    rows = file_rows(df, at)
    filed = [r for r in rows if r.get("filed")]
    print(f"rule 4' at F_att {at:g}: {len(filed)} of {len(rows)} filed")
    for r in filed:
        print(
            f"    {r['cell']} {r['est']} {r['band']}: {r['x']}/{r['n']} = {r['point']:.4f} "
            f"p {r['p']:.3g}"
        )
    flags = []
    for r in rows:
        if not C.BY_NAME[r["cell"]]["gated"] and r["band"] != NEAR:
            flag = (
                not C.BY_NAME[r["cell"]]["cross_fit"]
                and r["band"] != "whole"
                and r["n"] >= BAND_MIN
                and r["cp_lo"] < CP_BAR
            )
            if flag:
                flags.append(r)
            print(
                f"  reported {r['cell']} {r['est']} {r['band']}: {r['x']}/{r['n']} = "
                f"{r['point']:.4f} CP99 lo {r['cp_lo']:.4f}{' FLAG' if flag else ''}"
            )
    reasons = []
    if raw["outcome"] != "fail":
        reasons.append(f"raw control {raw['outcome']} at {at:g}")
    if flags:
        reasons.append(f"{len(flags)} in-sample flag(s)")
    if not err <= ERR_MAX:
        reasons.append(f"error flag share {err:.4f} > {ERR_MAX}")
    valid = not reasons
    if not valid:
        print(
            f"INVALID ({'; '.join(reasons)}): no selection stands; rule 6' goes to Eric"
        )
    elif sel is None:
        print("NO CANDIDATE PASSES WITH EVERY LARGER ONE: rule 6'")
    else:
        print(f"SELECTED F_att = {sel:g}")
    out = os.path.join(HERE, "result", f"select-{key}.json") if not a.smoke else None
    if out:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(
                {
                    "key": key,
                    "pool_null": a.pool_null,
                    "valid": valid,
                    "invalid_reasons": reasons,
                    "selected": sel if valid else None,
                    "rule_selection": sel,
                    "supported_share": {str(k): v for k, v in share.items()},
                    "controls": {
                        "raw": {"at": at, **raw},
                        "in_sample_flags": flags,
                        "error_share": err,
                        "error_max": ERR_MAX,
                    },
                    "candidates": {str(k): v for k, v in res.items()},
                    "file": rows,
                },
                fh,
                indent=1,
                default=float,
            )


if __name__ == "__main__":
    main()
