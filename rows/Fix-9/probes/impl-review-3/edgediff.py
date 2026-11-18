"""Diff bin_edges between 5b6867c5 (old) and 9debbd19 (new) on synthetic laws.

usage: python edgediff.py OLD_density.py NEW_density.py R
"""
import importlib.util
import sys
import zlib

import numpy as np

sys.path.insert(0, "/home/user/cleverly-tmle/src")
import cleverly.learners  # noqa: E402,F401


def load(path, name):
    spec = importlib.util.spec_from_file_location(f"cleverly.learners.{name}", path)
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "cleverly.learners"
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


old = load(sys.argv[1], "_d_old")
new = load(sys.argv[2], "_d_new")
R = int(sys.argv[3])


def normal(rng, n):
    return rng.standard_normal(n)


def t3(rng, n):
    return rng.standard_t(3, n)


def bimodal(rng, n):
    m = rng.random(n) < 0.3
    return np.where(m, 6 + rng.standard_normal(n), rng.standard_normal(n))


def far_cluster(rng, n):  # C-like: 0.15% far cluster at +13 sd, spread 1
    m = rng.random(n) < 0.0015
    return np.where(m, 13 + rng.standard_normal(n), rng.standard_normal(n))


def far_cluster_low(rng, n):
    return -far_cluster(rng, n)


def two_far_clusters(rng, n):  # clusters on both sides and two on the top
    u = rng.random(n)
    a = rng.standard_normal(n)
    a = np.where(u < 0.0012, 9 + 0.5 * rng.standard_normal(n), a)
    a = np.where((u >= 0.0012) & (u < 0.0024), 16 + 0.5 * rng.standard_normal(n), a)
    a = np.where((u >= 0.0024) & (u < 0.0036), -10 + 0.5 * rng.standard_normal(n), a)
    return a


def tight_clusters(rng, n):  # tiny far clusters of exactly 3 rows and 25 rows
    a = rng.standard_normal(n - 28)
    return np.concatenate([a, 8 + 0.01 * rng.standard_normal(3), 15 + 0.1 * rng.standard_normal(25)])


def exponential(rng, n):
    return rng.exponential(1.0, n)


def lognormal(rng, n):
    return rng.lognormal(0.0, 1.0, n)


def rounded_t3(rng, n):  # heavy ties
    return np.round(rng.standard_t(3, n), 1)


def t2(rng, n):
    return rng.standard_t(2, n)


def cauchy(rng, n):
    return rng.standard_cauchy(n)


def t5(rng, n):
    return rng.standard_t(5, n)


ALL = dict(

    normal=normal,
    t3=t3,
    bimodal=bimodal,
    far_cluster=far_cluster,
    far_cluster_low=far_cluster_low,
    two_far_clusters=two_far_clusters,
    tight_clusters=tight_clusters,
    exponential=exponential,
    lognormal=lognormal,
    rounded_t3=rounded_t3,
)
LAWS = dict(t5=t5, t2=t2, cauchy=cauchy) if len(sys.argv) > 4 else ALL

for name, f in LAWS.items():
    for n in (2_000, 20_000):
        changed, thin_old, thin_new, iso_old, iso_new = [], 0, 0, 0, 0
        for r in range(R):
            rng = np.random.default_rng([20261114, zlib.crc32(name.encode()), n, r])
            a = f(rng, n)
            b = new.default_density_bins(n)
            try:
                e0, e1 = old.bin_edges(a, b), new.bin_edges(a, b)
            except Exception as exc:  # noqa: BLE001
                print(name, n, r, "error", exc)
                continue
            c0, c1 = np.histogram(a, e0)[0], np.histogram(a, e1)[0]
            # one-row bins flanked by empty bins (isolated single doses), and thin non-empty bins
            def isolated(c):
                return sum(
                    1
                    for i in range(1, len(c) - 1)
                    if c[i] == 1 and c[i - 1] == 0 and c[i + 1] == 0
                )
            iso_old += isolated(c0)
            iso_new += isolated(c1)
            thin_old += int(np.sum((c0 > 0) & (c0 < 20)))
            thin_new += int(np.sum((c1 > 0) & (c1 < 20)))
            if e0.shape != e1.shape or not np.array_equal(e0, e1):
                changed.append(r)
        print(
            f"{name:18s} n={n:6d} changed {len(changed):4d}/{R}"
            f"  thin(<20) bins old {thin_old:5d} new {thin_new:5d}"
            f"  isolated-1 old {iso_old:4d} new {iso_new:4d}  first {changed[:6]}",
            flush=True,
        )
