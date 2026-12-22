"""X310 pilot supplement: the second-order remainder each adaptive fit actually has.

Refits the pilot's own draws and seeds (``k10`` s0 and ``k2`` s0, the five ``ad`` cells) and
records, per estimand, the held-out mean of the remainder's product with the laws' exact
nuisances. It gates nothing.

With fitted nuisances held fixed, every estimator here is the mean of a curve ``D_hat`` plus a
mean-zero part. For a regimen ``d`` write ``g_t`` for the treatment probability of the regimen's
arm, ``c_t`` for the retention, ``W_t = prod_{s<=t} 1{A_s = d_s, C_s = 1} / (g_hat_s c_hat_s)``
and ``Q_t`` for the true sequential regression. Telescoping gives the exact identity

    E[D_hat] - psi = sum_t E[ W_{t-1} (1 - g_t c_t / (g_hat_t c_hat_t)) (Q_hat_t - Q_t) ].

``c_hat_t`` is fitted at the observed arm only, so the factor is written as
``(1 - g/g_hat) + (1{A_t = d_t}/g_hat)(1 - c/c_hat)``, which has the same conditional mean.

IPSI estimates its own policy ``q_hat_t(a) = tilt(g_hat_t)``, whose curve has the tilt's
derivative term, so its node-``t`` summand is

    W_{t-1} { sum_a q_hat_a (g_a / g_hat_a)(Q_a - Q_hat_a)
              + (q_hat_A / g_hat_A)(c_A / c_hat_A - 1)(Q_A - Q_hat_A)
              + delta (g - g_hat)(Q_hat_1 - Q_hat_0) / (delta g_hat + 1 - g_hat)^2
              + sum_a q_hat_a Q_hat_a - sum_a q_a Q_a },

with ``W_t`` the product of ``q_hat_s(A_s) 1{C_s = 1} / (g_hat_s(A_s) c_hat_s)``.

BlipProjection, law N. Node 1: the difference of the two regimens' summands ``(1, 0)`` and
``(0, 0)``, projected: ``M_1^{-1} E[w phi_1 (h^1 - h^0)]``. Node 2: with ``F = (w phi gamma,
vech(w phi phi'))`` and ``R_1 = E[F | W, A_1]``, the bias of the mean of ``F`` is
``E[(1 - pi/pi_hat)(R_hat_1 - R_1)] + E[(C_1/pi_hat) w phi (h^1 - h^0)]`` (the second part for
the first three components only), and the coefficient's is ``M_2^{-1}(bias_b - bias_M beta)``.

``Q_hat`` is the targeted regression (``r2``), the one the estimate uses; ``r2_initial`` is the
same with the untargeted one.

Usage (``PYTHONPATH=src:.`` at the pinned checkout)::

    python x310_remainder.py run --output DIR [--draws 100] [--cells tmle,ltmle] [--jobs 4]
        [--shard i/m]
    python x310_remainder.py read --output DIR [--pilot CKPT_RECORDS_DIR]
"""

from __future__ import annotations

import argparse
import json
import os
import time
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import x310_pilot as p

CELLS = ("tmle", "ltmle", "sdr", "ipsi", "blip")
FITS = (("k10", 10), ("k2", 2))
COST = {"tmle": 15, "ltmle": 38, "sdr": 54, "ipsi": 62, "blip": 65}
KINDS = ("targeted", "initial")


def static_terms(indicator, g_hat, g, c_hat, c, before, q_hat, q):
    """One node's summand of a static regimen, per row (zero off ``before``'s support)."""
    factor = (1.0 - g / g_hat) + indicator / g_hat * (1.0 - c / c_hat)
    out = before * factor * (q_hat - q)
    return np.where(before == 0.0, 0.0, out)


def tmle_remainder(result: Any, frame: Any) -> dict[str, dict[str, float]]:
    dgp = p._point_dgp("ad")
    w = frame[[c for c in frame.columns if c.startswith("W")]].to_numpy(float)
    a_obs = frame["A"].to_numpy(float)
    r = result.single()
    g1_hat = np.asarray(r.nuisance.propensity.arm(1.0), dtype=float)
    g1 = np.asarray(dgp.propensity(w), dtype=float)
    ones = np.ones(len(w))
    sources = {"initial": r.nuisance.outcome.arms, "targeted": r.fluctuations["mean"].targeted.arms}
    out = {}
    for kind, arms in sources.items():
        total = 0.0
        for a, sign in ((1.0, 1.0), (0.0, -1.0)):
            gh, g = (g1_hat, g1) if a else (1.0 - g1_hat, 1.0 - g1)
            q = np.asarray(dgp.outcome_mean(w, a, None), dtype=float)
            q_hat = np.asarray(arms[a], dtype=float)
            total += sign * static_terms(a_obs == a, gh, g, ones, ones, ones, q_hat, q).mean()
        out[kind] = {"ate": float(total)}
    return out


def _mechanism(m: Any) -> tuple[np.ndarray, ...]:
    return (
        np.asarray(m.treatment_observed[0], dtype=float)[:, 1],
        np.asarray(m.treatment_observed[1], dtype=float)[:, 1],
        np.asarray(m.censoring_observed[0], dtype=float),
        np.asarray(m.censoring_observed[1], dtype=float),
    )


def long_remainder(est: str, result: Any, frame: Any) -> dict[str, dict[str, float]]:
    w1, w2, a1, l2, a2 = (
        np.nan_to_num(frame[c].to_numpy(float)) for c in ("W1", "W2", "A1", "L2", "A2")
    )
    kept = (frame["C1"].to_numpy(float) == 1.0).astype(float)
    g1h, g2h, c1h, c2h = _mechanism(result.mechanism)
    g1, c1 = p.long_g1(w1, w2), p.long_c1(w1, a1)
    g2, c2 = p.long_g2(w2, a1, l2), p.long_c2(l2)
    ones = np.ones_like(w1)
    out: dict[str, dict[str, float]] = {}
    for kind in KINDS:
        value = {}
        for label, fit in result.fits.items():
            s1, s2 = p._step(fit, 1), p._step(fit, 2)
            if est == "ipsi":
                delta = p.DELTA if label == "double" else 1.0
                plan = ("tilt", delta)
                q1 = [p.long_q1(w1, w2, np.full_like(w1, a), plan) for a in (0, 1)]
                q2 = [p._long_q2(w1, w2, l2, a1, float(a)) for a in (0, 1)]
                q1h, q2h = (np.asarray(getattr(s, f"{kind}_by_arm"), dtype=float) for s in (s1, s2))
                ratio1 = _tilt_ratio(g1h, a1, delta)
                before = kept * ratio1 / c1h
                total = _tilt_terms(delta, ones, a1, g1h, g1, c1h, c1, q1h, q1)
                total = total + _tilt_terms(delta, before, a2, g2h, g2, c2h, c2, q2h, q2)
            else:
                d = 1.0 if label == "always" else 0.0
                arm = lambda g: g if d == 1.0 else 1.0 - g  # noqa: E731
                q1 = p.long_q1(w1, w2, np.full_like(w1, d), int(d))
                q2 = p._long_q2(w1, w2, l2, d, d)
                q1h, q2h = (np.asarray(getattr(s, kind), dtype=float) for s in (s1, s2))
                follow = a1 == d
                before = kept * follow / (arm(g1h) * c1h)
                total = static_terms(follow, arm(g1h), arm(g1), c1h, c1, ones, q1h, q1)
                total = total + static_terms(
                    a2 == d, arm(g2h), arm(g2), c2h, c2, before, q2h, q2
                )
            value[label] = float(np.mean(total))
        if est == "ipsi":
            pair = (value["double"], value["double"] - value["natural"])
            out[kind] = dict(zip(p.IPSI_ESTIMANDS, pair, strict=True))
        else:
            pair = (value["always"], value["always"] - value["never"])
            out[kind] = dict(zip(p.STATIC_ESTIMANDS, pair, strict=True))
    return out


def _tilt_ratio(g: np.ndarray, a: np.ndarray, delta: float) -> np.ndarray:
    q = p._tilt(g, delta)
    return np.where(a == 1.0, q / g, (1.0 - q) / (1.0 - g))


def _tilt_terms(delta, before, a, gh, g, ch, c, q_hat, q):
    qh1, q1 = p._tilt(gh, delta), p._tilt(g, delta)
    q_hat = [q_hat[:, 0], q_hat[:, 1]]
    main = qh1 * g / gh * (q[1] - q_hat[1]) + (1 - qh1) * (1 - g) / (1 - gh) * (q[0] - q_hat[0])
    at_a = np.where(a == 1.0, q[1] - q_hat[1], q[0] - q_hat[0])
    retained = _tilt_ratio(gh, a, delta) * (c / ch - 1.0) * at_a
    slope = delta * (g - gh) * (q_hat[1] - q_hat[0]) / (delta * gh + 1.0 - gh) ** 2
    plan = qh1 * q_hat[1] + (1 - qh1) * q_hat[0] - q1 * q[1] - (1 - q1) * q[0]
    return np.where(before == 0.0, 0.0, before * (main + retained + slope + plan))


@cache
def _blip_setup() -> tuple[Any, Any, Any]:
    from tests.studies import blip_projection as bp
    from tests.studies import blip_projection_laws as laws

    return bp, laws.LAW_N, (bp._law_n_grams(), laws.LAW_N.projections())


def blip_remainder(result: Any, frame: Any) -> dict[str, dict[str, float]]:
    bp, law, (grams, beta) = _blip_setup()
    w1, w2, a1, l2, a2 = (
        np.nan_to_num(frame[c].to_numpy(float)) for c in ("W1", "W2", "A1", "L2", "A2")
    )
    kept = frame["C1"].to_numpy(float) == 1.0
    first, second = (fit.repeats[0] for fit in result.node_fits)
    weight = law.weight(w2)
    ones = np.ones_like(w1)
    names = law.names()
    out: dict[str, dict[str, float]] = {}
    for kind in KINDS:
        # Node 1: regimens (a, 0).
        g1h, g2h, c1h, c2h = _mechanism(first.mechanism)
        g1, c1 = law.a1(w1, w2), law.c1(w1, w2, a1)
        g2, c2 = law.a2(w1, w2, a1, l2), law.c2(w1, w2, l2, a2)
        h = {}
        for fit in first.fits.values():
            a, ref = (float(v) for v in fit.regimen.values)
            assert ref == 0.0
            pl = law.l2(w1, w2, a)
            q1 = pl * law.y(w1, w2, a, 1.0, 0.0) + (1.0 - pl) * law.y(w1, w2, a, 0.0, 0.0)
            q2 = law.y(w1, w2, a, l2, 0.0)
            q1h, q2h = (np.asarray(getattr(p._step(fit, t), kind), dtype=float) for t in (1, 2))
            gh, g = (g1h, g1) if a else (1.0 - g1h, 1.0 - g1)
            before = kept * (a1 == a) / (gh * c1h)
            h[a] = static_terms(a1 == a, gh, g, c1h, c1, ones, q1h, q1) + static_terms(
                a2 == 0.0, 1.0 - g2h, 1.0 - g2, c2h, c2, before, q2h, q2
            )
        phi = np.column_stack([ones, w2])
        node1 = np.linalg.solve(grams[1], (weight * (h[1.0] - h[0.0])) @ phi / len(w1))

        # Node 2: the sub-panel holds the retained units in frame order.
        gh = np.asarray(second.mechanism.treatment_observed[0], dtype=float)[:, 1]
        ch = np.asarray(second.mechanism.censoring_observed[0], dtype=float)
        s1, s2, sa, sl, s_a2 = (x[kept] for x in (w1, w2, a1, l2, a2))
        g, c = law.a2(s1, s2, sa, sl), law.c2(s1, s2, sl, s_a2)
        h = {}
        for fit in second.fits.values():
            (a,) = (float(v) for v in fit.regimen.values)
            q_hat = np.asarray(getattr(p._step(fit, 1), kind), dtype=float)
            ga_hat, ga = (gh, g) if a else (1.0 - gh, 1.0 - g)
            one = np.ones_like(s1)
            h[a] = static_terms(
                s_a2 == a, ga_hat, ga, ch, c, one, q_hat, law.y(s1, s2, sa, sl, a)
            )
        pi_hat = np.asarray(result.retention.factors[:, 0], dtype=float)
        prefix = result.prefix_fits[1]
        r_hat = np.asarray(getattr(prefix, kind)[0], dtype=float)
        bias = ((1.0 - c1 / pi_hat)[:, None] * (r_hat - bp.stage_b_target(w1, w2, a1))).mean(0)
        sub_phi = np.column_stack([np.ones_like(s1), sl, sa])
        bias[:3] += (weight[kept] * (h[1.0] - h[0.0]) / pi_hat[kept]) @ sub_phi / len(w1)
        upper = np.triu_indices(3)
        bias_m = np.zeros((3, 3))
        bias_m[upper] = bias[3:]
        bias_m = bias_m + bias_m.T - np.diag(np.diag(bias_m))
        node2 = np.linalg.solve(grams[2], bias[:3] - bias_m @ beta[2])
        out[kind] = {n: float(v) for n, v in zip(names, [*node1, *node2], strict=True)}
    return out


def run_draw(est: str, draw: int) -> dict[str, Any]:
    cell = f"{est}:ad"
    seed = p.data_seed(cell, draw)
    if est == "tmle":
        frame, truth = p.draw_point("ad", seed)
    elif est == "blip":
        frame, truth = p.draw_blip("ad", seed), p.blip_truths("ad")
    else:
        frame, truth = p.draw_long(seed), p.long_truths(est)
    record: dict[str, Any] = {"cell": cell, "draw": draw, "fits": {}}
    for name, k in FITS:
        fit_seed = p.fit_seed(cell, draw, k, 0, 1)
        start = time.perf_counter()
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                if est == "tmle":
                    result = p.fit_point("ad", frame, k, 1, fit_seed)
                elif est == "blip":
                    result = p.fit_blip("ad", frame, k, fit_seed)
                else:
                    result = p.fit_sequential(est, "ad", frame, k, 1, fit_seed)
        except (ValueError, ArithmeticError) as exc:  # a refused fit; anything else stops the run
            record["fits"][name] = {"error": f"{type(exc).__name__}: {exc}"[:500]}
            continue
        if est == "tmle":
            r2 = tmle_remainder(result, frame)
        elif est == "blip":
            r2 = blip_remainder(result, frame)
        else:
            r2 = long_remainder(est, result, frame)
        rows = {row["estimand"]: row for row in p._rows(result.to_frame(), truth)}
        record["fits"][name] = {
            "seconds": time.perf_counter() - start,
            "rows": {
                e: {
                    "psi": row["psi"],
                    "se": row["se"],
                    "truth": row["truth"],
                    "r2": r2["targeted"][e],
                    "r2_initial": r2["initial"][e],
                }
                for e, row in rows.items()
            },
        }
    return record


def _task(args: tuple[str, int, str]) -> tuple[str, int, float]:
    est, draw, output = args
    target = Path(output) / est / f"{draw:04d}.json"
    if target.exists():
        return est, draw, 0.0
    start = time.perf_counter()
    record = run_draw(est, draw)
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".partial")
    partial.write_text(json.dumps(record))
    os.replace(partial, target)
    return est, draw, time.perf_counter() - start


def run(args: argparse.Namespace) -> None:
    index, count = (int(x) for x in args.shard.split("/"))
    tasks = [(e, d, args.output) for d in range(args.draws) for e in args.cells.split(",")]
    tasks = tasks[index - 1 :: count]
    tasks.sort(key=lambda t: (t[1] // 20, -COST[t[0]]))
    done = 0
    with ProcessPoolExecutor(args.jobs) as pool:
        for future in as_completed([pool.submit(_task, t) for t in tasks]):
            est, draw, seconds = future.result()
            done += 1
            print(f"{done}/{len(tasks)} {est} {draw} {seconds:.0f}s", flush=True)


def read(args: argparse.Namespace) -> None:
    rng = np.random.default_rng(310)
    print("| cell, estimand | K | draws | mean R2 / SE [99%] | untargeted | mean error / SE [99%] |")
    print("| --- | --- | --- | --- | --- | --- |")
    moved = compared = 0
    for est in CELLS:
        records = [json.loads(f.read_text()) for f in sorted(Path(args.output, est).glob("*.json"))]
        if not records:
            continue
        for name, _ in FITS:
            good = [r for r in records if "rows" in r["fits"][name]]
            for e in good[0]["fits"][name]["rows"]:
                rows = [r["fits"][name]["rows"][e] for r in good]
                se = np.array([x["se"] for x in rows], dtype=float)
                columns = [
                    np.array([x["r2"] for x in rows]),
                    np.array([x["r2_initial"] for x in rows]),
                    np.array([x["psi"] - x["truth"] for x in rows]),
                ]
                pick = rng.integers(len(rows), size=(4000, len(rows)))
                cells = []
                for value in columns:
                    boot = value[pick].mean(1) / se[pick].mean(1)
                    lo, hi = np.quantile(boot, [0.005, 0.995])
                    cells.append((value.mean() / se.mean(), lo, hi))
                a, b, c = cells
                print(
                    f"| {est}:ad {e} | {name} | {len(rows)} | {a[0]:+.3f} [{a[1]:+.3f}, "
                    f"{a[2]:+.3f}] | {b[0]:+.3f} | {c[0]:+.3f} [{c[1]:+.3f}, {c[2]:+.3f}] |"
                )
                if args.pilot:
                    for r, x in zip(good, rows, strict=True):
                        path = Path(args.pilot).glob(f"*/records/{est}_ad/{r['draw']:04d}.json")
                        old = json.loads(next(path).read_text())
                        fit = next(f for f in old["fits"] if f["fit"] == name and f["split"] == 0)
                        psi = next(row["psi"] for row in fit["rows"] if row["estimand"] == e)
                        compared += 1
                        moved += abs(psi - x["psi"]) > 1e-6
    if args.pilot:
        print(f"\nEstimates that differ from the pilot's record by over 1e-6: {moved} of {compared}")


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("--output", required=True)
    r.add_argument("--draws", type=int, default=100)
    r.add_argument("--cells", default=",".join(CELLS))
    r.add_argument("--jobs", type=int, default=4)
    r.add_argument("--shard", default="1/1")
    d = sub.add_parser("read")
    d.add_argument("--output", required=True)
    d.add_argument("--pilot")
    args = parser.parse_args()
    run(args) if args.command == "run" else read(args)


if __name__ == "__main__":
    main()
