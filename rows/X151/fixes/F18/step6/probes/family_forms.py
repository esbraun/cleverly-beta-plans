"""Design review 1, M-6: the filed family in both forms, after the pilot fill.

Each gated reading's predictive (the study's ``forecasts()``) beside its plug-in (the filed
points taken as the truth: the run's own sampling noise only), the families of both, and each
gated cell's ``R`` against ``N_max`` with its sizing. Usage, from the cleverly-tmle checkout::

    PYTHONPATH=src:. python <this file> <out.txt>
"""

import math
import sys
import zlib

import numpy as np
from scipy import stats
from tests.studies import sparse_arm_support as s

D = s.POWER_DRAWS


def binom_pass(p: float, N: float, bar: float) -> float:
    N = max(round(N), 1)
    return float(stats.binom.sf(s.xstar(N, bar) - 1, N, p))


def plugin() -> dict[str, float]:
    out: dict[str, float] = {}
    for c, e in s.CALIBRATION:
        out[f"calibration {c}/{e}"] = s.reading_plugin(c, e, s.BY_NAME[c].R)
    for c, e in s.COVERAGE:
        out[f"coverage {c}/{e}"] = s.reading_plugin(c, e, s.BY_NAME[c].R)
    for band in s.BANDS:
        for grp in band.members:
            n, x, N = s.band_counts(band, grp)
            out[f"{band.name} {grp}"] = binom_pass(x / n, N, band.bar)
    rng = np.random.default_rng([s.POWER_SEED, 1])
    n = np.zeros((2, D))
    x = np.zeros((2, D))
    for cell, R in s.ATT_POOL.items():
        d = s.inputs()["att_pool"][cell]
        n1 = rng.binomial(R, d["n1"] / d["N"], size=D)
        n2 = rng.binomial(R - n1, d["n2"] / (d["N"] - d["n1"]))
        for j, (nj, k, m) in enumerate(((n1, "x1", "n1"), (n2, "x2", "n2"))):
            n[j] += nj
            x[j] += rng.binomial(nj, d[k] / d[m])
    out["att_pool"] = float(np.mean(s.att_pool_verdicts(n, x)))
    pv = []
    for c in sorted(s.ATT_POOL):
        rd = s.inputs()["att_rule1"][c]
        for band, _lo, _hi in s.ATT_RULE1_BANDS:
            d = rd["bands"][band]
            m = round(d["n"] * s.ATT_POOL[c] / rd["N"])
            if m < s.ATT_RULE1_MIN:
                continue
            pv.append(stats.binom.cdf(rng.binomial(m, d["x"] / d["n"], size=D), m, s.ATT_RULE1_NULL))
    out["att_rule1"] = float(np.mean(np.min(pv, axis=0) > s.ATT_RULE1_ALPHA / len(pv)))
    for est in s.ATT4:
        sh = {}
        for c in s.RULE3_CELLS:
            d = s.inputs()["rule3"]["shares"][c][est]
            R = s.BY_NAME[c].R
            sh[c] = np.random.default_rng([s.POWER_SEED, zlib.crc32(c.encode())]).binomial(
                R, d["x"] / d["N"], size=D
            ) / R
        law = ((sh["iid_equal100"] + sh["iid_equal100_noid"]) / 2 + sh["ct_equal100"]) / 2
        out[f"rule3a {est}"] = float(np.mean(law >= s.RULE3_SHARE))
        d = s.inputs()["rule3"]["multiplier"][est]
        grow = math.sqrt(d["n"] / s.BY_NAME["iid_equal100_noid"].R)
        med = stats.norm.cdf((s.RULE3_MEDIAN - d["median"]) / (d["median_sd"] * grow))
        p90 = stats.norm.cdf((s.RULE3_P90 - d["p90"]) / (d["p90_sd"] * grow))
        out[f"rule3b {est}"] = float(med * p90)
    m = s.inputs()["mutations"]
    for name in ("bare", "uncal"):
        band = s.BAND_BY_NAME["near-floor" if name == "bare" else "stratum"]
        holds = 1.0
        for grp in band.members:
            _n, _x, N = s.band_counts(band, grp)
            holds *= binom_pass(m[name][grp]["x"] / m[name][grp]["n"], N, band.bar)
        out[f"mutation {name}"] = 1.0 - holds
    d = m["wrong_arm"]
    R = s.BY_NAME[d["cell"]].R
    out["mutation wrong_arm"] = float(
        stats.norm.cdf((d["drop"] - s.WRONG_ARM_SHARE_DROP) / (d["drop_sd"] / math.sqrt(R)))
    )
    d = m["att_weight"]
    R = s.BY_NAME[d["cell"]].R
    N = R * d["n"] / d["N"]
    out["mutation att_weight"] = 1.0 - binom_pass(d["x"] / d["n"], N, s.COVERAGE_BAR)
    R = s.BY_NAME["M1_identity"].R
    p = 1.0
    for est in ("ey1", "ate"):
        d = m["M1"][est]
        p *= float(stats.norm.cdf((s.CONTROL_WIDTH_BAR - d["width_ratio"]) / (d["width_sb"] * math.sqrt(d["n"] / R))))
    out["mutation M1"] = p
    return out


def main() -> None:
    pred = {k: f.pass_probability for k, f in s.forecasts().items()}
    plug = plugin()
    assert set(pred) == set(plug), set(pred) ^ set(plug)
    lines = [f"{'reading':46s} predictive plug-in"]
    for k in sorted(pred, key=lambda k: pred[k]):
        lines.append(f"{k:46s} {pred[k]:.4f}     {plug[k]:.4f}")
    fam = float(np.prod(list(pred.values())))
    famp = float(np.prod(list(plug.values())))
    att = ("att_rule1", "rule3a att")
    lines.append(f"family predictive {fam:.3f}; plug-in {famp:.3f}")
    lines.append(
        "family without att_rule1 and rule3a att: predictive "
        f"{float(np.prod([v for k, v in pred.items() if k not in att])):.3f}; plug-in "
        f"{float(np.prod([v for k, v in plug.items() if k not in att])):.3f}"
    )
    lines.append("gated cells: R, N_max, sized_R (a cell at N_max below its base R would fall back)")
    for cell in s.CELLS:
        if cell.gated:
            tag = "AT N_MAX" if cell.R == cell.n_max else ""
            lines.append(f"  {cell.name:22s} R={cell.R:6d} N_max={cell.n_max:6d} sized={s.sized_R(cell)} {tag}")
    text = "\n".join(lines) + "\n"
    open(sys.argv[1], "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
