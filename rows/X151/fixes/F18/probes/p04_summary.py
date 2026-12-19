"""Read P04's per-draw records and check the plan's filed predictions P0-P8 (section 5, step 1).

    PYTHONPATH=src:.:<probes dir> python p04_mechanism.py summarize <out_dir> <out.txt>

Contrasts are paired on common draws: a1-a8 share draws 0-599, and a10's known-g baseline (the
plan's a10k) is its ``known`` variant on the same fits. A ratio's paired SD is the SD of 2,000
bootstrap resamples of the draws (fixed seed). A prediction filed as a centre and a tolerance
fails only when it misses by more than both the tolerance and three measured paired SDs (plan:
"How contrasts are read"); a prediction filed as a range is read as filed, with its paired SD
printed. R1v's SE is the raw fit's shipped SE times replay(alpha*) / replay(raw g clipped to the
auto bound), the plug-in the shipped SE reads.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

EST = ("ey1", "ate")
BOOT = 2000


def _load(out_dir: str) -> dict:
    recs: dict[str, dict[int, dict]] = {}
    for path in sorted(Path(out_dir).glob("*.jsonl")):
        for line in path.read_text().splitlines():
            if line.strip():
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                recs.setdefault(r["arm"], {})[int(r["rep"])] = r
    return recs


def _truth() -> dict:
    from tests.studies import sparse_arm_support as s

    return s.inputs()["truths"]["scale_L0.0065_noid"]


class Reader:
    def __init__(self, recs):
        self.recs = recs
        self.rng = np.random.default_rng(20261219)

    def reps(self, *arms):
        common = None
        for a in arms:
            keys = set(self.recs.get(a, {}))
            common = keys if common is None else common & keys
        return sorted(common or ())

    def base(self, arm, e, k, reps, *, shipped=False):
        """The known-g baseline: a8's fits, or a10's ``known`` variant."""
        if arm == "a10":
            return self.col("a10", "known", e, k, reps, shipped=shipped)
        return self.col("a8", "raw", e, k, reps, shipped=shipped)

    def col(self, arm, variant, e, k, reps, *, shipped=False):
        out = []
        for r in reps:
            row = self.recs[arm][r]["variants"][variant][e]
            v = row[k]
            if shipped and k == 1:
                v = v * math.sqrt(row[3])
            out.append(v)
        return np.asarray(out, dtype=float)

    def boot(self, fn, n):
        idx = self.rng.integers(0, n, size=(BOOT, n))
        vals = np.array([fn(i) for i in idx])
        return float(np.std(vals, ddof=1))


def _fmt(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{d}f}"


def summarize(out_dir: str, out_txt: str) -> None:
    recs = _load(out_dir)
    truth = _truth()
    rd = Reader(recs)
    lines: list[str] = []
    say = lines.append

    say("P04 mechanism probe (X151-F18), development, not gated")
    say("draws per arm: " + ", ".join(f"{a} {len(v)}" for a, v in sorted(recs.items())))
    fits = {a: np.mean([r["fit_s"] for r in v.values()]) for a, v in recs.items()}
    say("mean first-fit seconds: " + ", ".join(f"{a} {fits[a]:.1f}" for a in sorted(fits)))
    say("")

    # Per arm and variant: coverage, SE/SD on the shipped basis, mean SE over a8 (or a10's known-g variant).
    say("arm  variant  est  draws  coverage  shipped SE/SD  raw SE/SD  SE/known (shipped)  "
        "paired SD  SE/known (raw)  mean c")
    ratios: dict[tuple, tuple] = {}
    for arm in sorted(recs):
        if arm != "a10" and "a8" not in recs:
            continue
        variants = list(next(iter(recs[arm].values()))["variants"])
        for v in variants:
            for e in EST:
                reps = rd.reps(arm) if arm == "a10" else rd.reps(arm, "a8")
                if not reps:
                    continue
                psi = rd.col(arm, v, e, 0, reps)
                lo = rd.col(arm, v, e, 6, reps)
                hi = rd.col(arm, v, e, 7, reps)
                cov = float(np.mean((lo <= truth[e]) & (truth[e] <= hi)))
                sd = float(np.std(psi, ddof=1))
                se_s = rd.col(arm, v, e, 1, reps, shipped=True)
                se_r = rd.col(arm, v, e, 1, reps)
                kb_s = rd.base(arm, e, 1, reps, shipped=True)
                kb_r = rd.base(arm, e, 1, reps)
                r_s = se_s.mean() / kb_s.mean()
                r_r = se_r.mean() / kb_r.mean()
                psd = rd.boot(lambda i: se_s[i].mean() / kb_s[i].mean(), len(reps))
                c = rd.col(arm, v, e, 2, reps)
                ratios[(arm, v, e)] = (r_s, psd, r_r)
                say(f"{arm:4s} {v:7s} {e:4s} {len(reps):5d}  {cov:.3f}  {se_s.mean() / sd:.3f}  "
                    f"{se_r.mean() / sd:.3f}  {r_s:.4f}  {psd:.4f}  {r_r:.4f}  {np.nanmean(c):.1f}")
    say("")

    def check(name, ok, detail):
        say(f"{name}: {'PASS' if ok else 'FAIL'}  {detail}")

    def r1v_se(arm, e, reps):
        return np.array([
            recs[arm][k]["variants"]["raw"][e][1] * math.sqrt(recs[arm][k]["variants"]["raw"][e][3])
            * recs[arm][k]["variants"]["o1k1"]["cal"]["replay"][e] / recs[arm][k]["replay"]["raw_bounded"][e]
            for k in reps
        ])

    def near(x, centre, tol, psd):
        return abs(x - centre) <= max(tol, 3 * psd)

    def in_range(x, lo, hi):
        return lo <= x <= hi

    # P0: SD(x)/SD(a8) in [0.98, 1.02] for a1-a5, a7.
    for arm in ("a1", "a2", "a3", "a4", "a5", "a7"):
        if arm not in recs or "a8" not in recs:
            continue
        reps = rd.reps(arm, "a8")
        for e in EST:
            x = rd.col(arm, "raw", e, 0, reps)
            y = rd.col("a8", "raw", e, 0, reps)
            r = np.std(x, ddof=1) / np.std(y, ddof=1)
            psd = rd.boot(lambda i: np.std(x[i], ddof=1) / np.std(y[i], ddof=1), len(reps))
            check(f"P0 {arm} {e}", near(r, 1.0, 0.02, psd), f"SD ratio {r:.4f} (paired SD {psd:.4f})")

    # P1: raw shortfall per arm, and the mechanistic bound.
    bands = {"a1": (0.90, 0.03), "a3": (0.91, 0.04), "a5": (0.85, 0.03), "a2": (1.01, 0.04),
             "a4": (1.01, 0.03)}
    for arm, (centre, tol) in bands.items():
        for e in EST:
            if (arm, "raw", e) in ratios:
                r, psd, _ = ratios[(arm, "raw", e)]
                check(f"P1 {arm} {e}", near(r, centre, tol, psd), f"SE/a8 {r:.4f}, filed {centre} +/- {tol} (paired SD {psd:.4f})")
    for e in EST:
        if ("a7", "raw", e) in ratios:
            r, psd, _ = ratios[("a7", "raw", e)]
            check(f"P1 a7 {e}", r <= 0.90 + 3 * psd, f"SE/a8 {r:.4f} <= 0.90 (paired SD {psd:.4f})")
    for arm in ("a1", "a2", "a3", "a4", "a5", "a7"):
        if arm not in recs:
            continue
        rs = list(recs[arm].values())
        for e in EST:
            for label, rk, bk in (("bounded", "raw_bounded", "B_g_bounded"), ("unbounded", "raw", "B_g")):
                ratio = np.mean([r["replay"][rk][e] / r["replay"]["true"][e] for r in rs])
                bound = np.mean([math.sqrt(max(0.0, 1 - r["replay"]["s"][e] + r["replay"]["s"][e] * r["region"][bk] ** 2)) for r in rs])
                check(f"P1-mech {arm} {e} {label}", bound - 0.01 <= ratio <= bound + 0.06,
                      f"replay ratio {ratio:.4f}, bound sqrt(1-s+sB_g^2) {bound:.4f}")

    # P2: R1 (o1k1) mean SE over a8 in [0.97, 1.10] on a1, a3, a5, a7, both bases.
    for arm in ("a1", "a3", "a5", "a7"):
        for e in EST:
            if (arm, "o1k1", e) in ratios:
                r, psd, rr = ratios[(arm, "o1k1", e)]
                check(f"P2 {arm} {e}", in_range(r, 0.97, 1.10) and in_range(rr, 0.97, 1.10),
                      f"shipped {r:.4f}, raw {rr:.4f} (paired SD {psd:.4f})")

    # P3: rigid Q (a6).
    if "a6" in recs and "a1" in recs:
        reps = rd.reps("a6", "a1")
        for e in EST:
            psi = rd.col("a6", "raw", e, 0, reps)
            se = rd.col("a6", "raw", e, 1, reps, shipped=True)
            r = se.mean() / np.std(psi, ddof=1)
            check(f"P3(i) a6 {e}", 0.94 <= r <= 1.10, f"raw shipped SE/SD {r:.4f}")
            x1 = rd.col("a1", "raw", e, 0, reps)
            r2 = np.std(psi, ddof=1) / np.std(x1, ddof=1)
            check(f"P3(ii) {e}", 0.82 <= r2 <= 0.97, f"SD(a6 raw)/SD(a1 raw) {r2:.4f}")
            p6 = rd.col("a6", "o1k1", e, 0, reps)
            p1 = rd.col("a1", "o1k1", e, 0, reps)
            r3 = np.std(p6, ddof=1) / np.std(x1, ddof=1)
            r3b = np.std(p6, ddof=1) / np.std(p1, ddof=1)
            check(f"P3(iii) {e}", 0.95 <= r3 <= 1.05,
                  f"SD(a6 R1)/SD(a1 raw) {r3:.4f}; SD(a6 R1)/SD(a1 R1) {r3b:.4f}")
            r1v = r1v_se("a6", e, reps).mean() / se.mean()
            check(f"P3(iv) {e}", r1v >= 1.05, f"R1v mean SE over raw a6's {r1v:.4f}")

    # P4: bound order on a1 and a4.
    for arm in ("a1", "a4"):
        if arm not in recs or "a8" not in recs:
            continue
        reps = rd.reps(arm, "a8")
        ev = np.array([recs[arm][k]["variants"]["o1k1"]["cal"]["any_level_below"] for k in reps])
        say(f"P4 {arm}: event share (a level set in R below the auto bound) {ev.mean():.3f}")
        cb = np.mean([recs[arm][k]["region"]["clip_binds"] for k in reps])
        ct = np.mean([recs[arm][k]["region"]["clipped_treated_R"] for k in reps])
        say(f"P4 {arm}: clip binds on raw g in R in {cb:.3f} of draws; mean clipped treated rows in R {ct:.2f}")
        if arm == "a4":
            rbm = np.array([recs[arm][k]["region"]["region_below"] for k in reps])
            say(f"P4 a4: region-wide t_R/N_R below the bound {rbm.mean():.3f}")
            for e in EST:
                k8 = rd.base(arm, e, 1, reps, shipped=True)
                o1 = rd.col(arm, "o1k1", e, 1, reps, shipped=True)
                o2 = rd.col(arm, "o2k1", e, 1, reps, shipped=True)
                for name, mask in (("t_R/N_R below", rbm), ("not below", ~rbm)):
                    if mask.sum():
                        say(f"P4 a4 {e} region split {name}: o1 - o2 (SE over a8) "
                            f"{(o1[mask].mean() - o2[mask].mean()) / k8[mask].mean():.4f}, n={mask.sum()}")
        for e in EST:
            k8 = rd.base(arm, e, 1, reps, shipped=True)
            o = {v: rd.col(arm, v, e, 1, reps, shipped=True) for v in ("o1k1", "o2k1", "o3k1")}
            for name, mask in (("event", ev), ("no event", ~ev)):
                if mask.sum() == 0:
                    say(f"P4 {arm} {e} {name}: no draws")
                    continue
                d12 = o["o1k1"][mask].mean() / k8[mask].mean() - o["o2k1"][mask].mean() / k8[mask].mean()
                if name == "event":
                    check(f"P4 {arm} {e} event", d12 >= 0.06, f"o1 - o2 (SE over a8) {d12:.4f}, n={mask.sum()}")
                else:
                    check(f"P4 {arm} {e} no event", abs(d12) <= 0.02, f"o1 - o2 {d12:.4f}, n={mask.sum()}")
            d13 = (o["o1k1"].mean() - o["o3k1"].mean()) / k8.mean()
            check(f"P4 {arm} {e} option 3", abs(d13) <= 0.02, f"o1 - o3 {d13:.4f}")

    # P5: cross-fit vs in sample.
    if "a1" in recs and "a5" in recs:
        reps = rd.reps("a1", "a5")
        B1 = np.array([recs["a1"][k]["region"]["B"] for k in reps])
        B5 = np.array([recs["a5"][k]["region"]["B"] for k in reps])
        D1 = np.array([recs["a1"][k]["region"]["disp"] or np.nan for k in reps])
        D5 = np.array([recs["a5"][k]["region"]["disp"] or np.nan for k in reps])
        check("P5 B", abs(np.mean(B1 - B5)) <= 0.03, f"mean B a1 - a5 {np.mean(B1 - B5):.4f}")
        check("P5 dispersion", np.nanmean(D1 - D5) >= 0.05, f"mean dispersion a1 - a5 {np.nanmean(D1 - D5):.4f}")

    # P6: the invariant.
    for arm in ("a1", "a5"):
        if arm not in recs:
            continue
        rs = list(recs[arm].values())
        unc = np.mean([r["variants"]["unc"]["cal"]["ctrl_only_R"] > 0 for r in rs])
        con = max(r["variants"]["o1k1"]["cal"]["ctrl_only_R"] for r in rs)
        check(f"P6 {arm} unconstrained", unc > 0.5, f"share of draws with control-only rows in R {unc:.3f}")
        check(f"P6 {arm} constrained", con == 0, f"max control-only rows in R {con}")
    if "a5" in recs:
        reps = rd.reps("a5")
        for e in EST:
            r = rd.col("a5", "o1k1", e, 1, reps).mean() / rd.col("a5", "unc", e, 1, reps).mean()
            check(f"P6 a5 {e} raw IC SE", r >= 1.02, f"constrained over unconstrained {r:.4f}")

    # P7: default library.
    for e in EST:
        if ("a10", "raw", e) in ratios:
            r, psd, _ = ratios[("a10", "raw", e)]
            shown = r + 3 * psd < 0.98
            say(f"P7 {e}: a10 over its known-g variant {r:.4f} (paired SD {psd:.4f}); shortfall {'shown' if shown else 'not shown'}")
            if shown and ("a10", "o1k1", e) in ratios:
                r1, p1, _ = ratios[("a10", "o1k1", e)]
                check(f"P7 {e} R1", in_range(r1, 0.97, 1.10), f"R1 over known g {r1:.4f} (paired SD {p1:.4f})")

    # P8: the estimator under R1.
    for arm in ("a1", "a5", "a7", "a10"):
        if arm not in recs:
            continue
        reps = rd.reps(arm)
        for e in EST:
            raw = rd.col(arm, "raw", e, 0, reps)
            r1 = rd.col(arm, "o1k1", e, 0, reps)
            sdr = np.std(r1, ddof=1) / np.std(raw, ddof=1)
            mse = np.mean((r1 - truth[e]) ** 2) / np.mean((raw - truth[e]) ** 2)
            p_sd = rd.boot(lambda i: np.std(r1[i], ddof=1) / np.std(raw[i], ddof=1), len(reps))
            p_mse = rd.boot(lambda i: np.mean((r1[i] - truth[e]) ** 2) / np.mean((raw[i] - truth[e]) ** 2), len(reps))
            check(f"P8 {arm} {e}", sdr <= 1.05 and mse <= 1.05,
                  f"SD ratio {sdr:.4f} (paired SD {p_sd:.4f}), MSE ratio {mse:.4f} (paired SD {p_mse:.4f})")
        for v in ("o1k1", "o1k5"):
            if v in recs[arm][reps[0]]["variants"]:
                for key, name in (("max_alpha_x_auto", "arm 1"), ("max_alpha0_x_auto", "arm 0")):
                    m = np.array([recs[arm][k]["variants"][v]["cal"][key] for k in reps])
                    q = np.percentile(m, [50, 90, 99])
                    say(f"P8 {arm} {v} {name}: max alpha* x auto bound, 50/90/99th {q[0]:.2f} / {q[1]:.2f} / {q[2]:.2f}")

    # R1v replay on a3, a5, a6, a7 and a10 (plan: reported beside R1).
    for arm in ("a3", "a5", "a6", "a7", "a10"):
        if arm not in recs:
            continue
        reps = rd.reps(arm) if arm == "a10" else rd.reps(arm, "a8")
        if not reps:
            continue
        for e in EST:
            v = r1v_se(arm, e, reps)
            kb = rd.base(arm, e, 1, reps, shipped=True)
            p = rd.boot(lambda i: v[i].mean() / kb[i].mean(), len(reps))
            r1 = ratios.get((arm, "o1k1", e), (float("nan"),))[0]
            say(f"R1v {arm} {e}: SE over known g {v.mean() / kb.mean():.4f} (paired SD {p:.4f}); R1 {r1:.4f}")

    # Mutations. M2 shuffles every rank, so its calibrated g is near the marginal: a grosser
    # mutation than the straddling level sets step 7's controls forecast from.
    for e in EST:
        if ("a1", "m2", e) in ratios:
            r, psd, _ = ratios[("a1", "m2", e)]
            check(f"M2 {e}", r <= 0.90, f"shuffled ranks SE/a8 {r:.4f}")
        if ("a1", "m3", e) in ratios:
            say(f"M3 {e}: calibration against 1(A != a), SE/a8 {ratios[('a1', 'm3', e)][0]:.4f}")
        if ("a1", "strict", e) in ratios:
            say(f"strict pooling {e}: SE/a8 {ratios[('a1', 'strict', e)][0]:.4f}")
    if "a1" in recs:
        rs = list(recs["a1"].values())
        for v in ("o1k1", "strict", "m2"):
            st = np.mean([r["variants"][v]["cal"]["straddling"] > 0 for r in rs])
            say(f"a1 {v}: share of draws with a level set straddling R and the high region {st:.3f}")

    Path(out_txt).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
