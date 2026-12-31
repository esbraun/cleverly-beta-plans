"""Paired diagnostic only. Run START COUNT kinds. Resumes by seed."""

import json
import sys
import time
import warnings
from dataclasses import replace
from pathlib import Path

import numpy as np
from cleverly.inference._hidden import _cuts, _gap, _reach
from cleverly.inference.delta import reference_quantile
from ordinary import sample
from reproduce import AdaptiveIPTW, ai, contrast, fit

warnings.filterwarnings("ignore")
original = AdaptiveIPTW._assemble
draws = []


def capture(self, data, nuisance, solved, *args):
    draws.append((data, nuisance, solved, self.form))
    return original(self, data, nuisance, solved, *args)


AdaptiveIPTW._assemble = capture


def blocks(draw, owner, initial=False):
    data, nuisance, solved, form = draw
    p = nuisance.regimes.column(owner)
    y = np.asarray(data.outcome)
    q = np.zeros_like(p)
    r = np.zeros_like(p)
    g = np.ones_like(p)
    for key in solved:
        if key.spec.owner != owner:
            continue
        use = key.spec.arm_weights.astype(bool)
        g0, R0 = key.mechanism_initial, key.regression_initial
        G, R = (
            (g0, R0)
            if form == "one_step" or initial
            else (key.mechanism, key.regression)
        )
        g[use] = np.broadcast_to(G[:, None], p.shape)[use]
        q[use] = np.broadcast_to(R0[:, None], p.shape)[use]
        r[use] = np.broadcast_to(R[:, None], p.shape)[use]
    load = (p * y[:, None] - r) / g
    return p, g, q, load


def addition(draw, alpha=0.05, one=1, zero=0, mask=None, initial=False, detail=False):
    data, nuisance, solved, form = draw
    a = np.asarray(data.treatment, int)
    y = np.asarray(data.outcome)
    w = np.asarray(data.weights) * (1 if mask is None else mask)
    p, g, q, l = blocks(draw, one, initial)
    u, h, s, m = blocks(draw, zero, initial)
    raw = np.asarray(nuisance.propensity.values)
    total = 0.0
    for j, d in enumerate(_gap(p, u).T):
        for sign, G, P in [(1, g, q), (-1, h, s)]:
            b = (sign * d > 0) & (w > 0)
            if not b.any():
                continue
            mass = w[b] * abs(d[b])
            obs = np.where(a[b] == j, y[b], np.nan)
            reach = _cuts(mass / G[b, j], mass, obs, P[b, j], alpha)
            with np.errstate(divide="ignore"):
                reach = max(reach, _reach(mass / raw[b, j], mass, obs, alpha))
            e = w[b] * (l[b, j] - m[b, j]) * (a[b] == j)
            v = np.sum(e**2) / w.sum() ** 2
            t = max(0.0, (reach / w.sum() / reference_quantile(alpha)) ** 2 - v)
            if detail:
                print(j, sign, b.sum(), np.isfinite(obs).sum(), reach / w.sum(), v, t)
            total += t
    return total


def oracle(kind, risk):
    if kind == "point":
        return (0.1 * (0.03 * 0.97 / 0.1 + 0.05 * 0.95 / 0.9) + 0.09 * 0.02**2) / 6000
    if kind == "long":
        return 0.14**2 * (0.0007 * 0.9993 / 0.24 + 0.0016 * 0.9984 / 0.14) / 3000
    return (
        0.05 * risk * (1 - risk) / 0.09 + 0.05 * 0.95 * (risk - 0.2) ** 2 / 9
    ) / 4000


def trial(i, kind):
    draws.clear()
    start = time.process_time()
    risk = 0.3 if "high" in kind else 0.1
    if kind.startswith("ord"):
        f, t = sample(i + 10000, kind[3:])
    elif kind.startswith("ai"):
        f, t = ai(i, int(kind[-1]), "one_step" if kind[2] == "o" else "targeted", risk)
    else:
        f, t = fit(i, kind)
    k, e = contrast(f)
    parts = [r.estimates[k] for r in f.repeats]
    if not e.supplies_inference:
        return dict(i=i, kind=kind, status=str(e.inference))
    V = np.array([r.variance for r in parts])
    T = np.array(
        [addition(d, e.alpha) for d in draws] if draws else [r._added for r in parts]
    )
    assert len(T) == len(V)
    B = V + np.array([(r.psi - e.psi) ** 2 for r in parts])
    base = np.median(B)
    assert np.isclose(base, e.variance, atol=1e-15)
    full = np.median(B + T)
    roots = base + np.sqrt(T).mean() ** 2
    factor = base * np.median(np.sqrt(1 + T / V)) ** 2

    def read(v):
        return replace(e, variance=v, skew_interval=True).plugin_interval

    def hit(z):
        return int(z[0] <= t <= z[1])

    z = read(full)
    out = dict(
        i=i,
        kind=kind,
        status="ok",
        old=hit(e.plugin_interval),
        normal=abs(e.psi - t) <= reference_quantile(e.alpha) * np.sqrt(full),
        skew=hit(read(base)),
        full=hit(z),
        roots=hit(read(roots)),
        factor=hit(read(factor)),
        anyT=int(max(T) > 0),
        moves=int(full > base),
        width=(z[1] - z[0]) / (e.plugin_interval[1] - e.plugin_interval[0]),
        rootwidth=np.sqrt(roots / full),
        factorwidth=np.sqrt(factor / full),
        psi=e.psi,
        se=np.sqrt(full),
        base=base,
        lo=z[0],
        hi=z[1],
        sec=time.process_time() - start,
    )
    if not kind.startswith("ord"):
        truth = oracle(kind, risk)
        out.update(
            oracle=hit(read(np.median(np.maximum(V, truth) + (B - V)))),
            exact=hit(read(truth)),
        )
    return out


if __name__ == "__main__":
    start, n = map(int, sys.argv[1:3])
    for i in range(start, start + n):
        for kind in sys.argv[3:]:
            path = Path(__file__).with_name(kind + ".txt")
            if path.exists() and any(
                json.loads(l)["i"] == i for l in path.read_text().splitlines()
            ):
                continue
            row = trial(i, kind)
            with path.open("a", newline="\n") as file:
                print(json.dumps(row, default=float), file=file)
            if i == start:
                print(row, flush=True)
