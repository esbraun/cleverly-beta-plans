import numpy as np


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


LAWS = dict(t5=t5, t2=t2, cauchy=cauchy, 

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
