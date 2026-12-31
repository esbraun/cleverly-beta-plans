"""Paired saved-fit replay and gate sizing. All rates except supported and shown metrics include losses."""

from compare import evaluate, ordinary, stress, np, pd, K, p, laws, t
from scipy.stats import binom
from contextlib import redirect_stdout


def replay(k):
    d, n = evaluate(k, "three")
    L, H = np.log(d.lo), np.log(d.hi)

    def limits(l, h, a):
        x = np.where(2 * abs(a) > d.se, K * a * d.se, 0.0)
        return l + np.minimum(x, 0.0), h + np.maximum(x, 0.0)

    lo, hi = limits(L, H, d.acc)
    rl, rh = limits(-H, -L, -d.acc)
    assert (rl == -hi).all() and (rh == -lo).all() and (lo <= L).all() and (hi >= H).all()
    assert (np.where(d.acc > 0, lo == L, hi == H)).all()
    d["above2"] = lo > np.log(d.truth)
    d["below2"] = hi < np.log(d.truth)
    d["hit2"] = ~(d.above2 | d.below2)
    d["len2"] = (hi - lo) / (H - L)
    d["raw2"] = (np.exp(hi) - np.exp(lo)) / (d.hi - d.lo)
    d["rej2"] = (lo > 0) | (hi < 0)
    assert not (d.hit & ~d.hit2).any()
    return d, n


def line(k, d, n):
    print(
        k,
        n,
        len(d),
        sum(d.sup),
        sum(d.on),
        sum(d.above2),
        sum(d.below2),
        *(
            f"{v:.6f}"
            for v in [
                *(d[c].sum() / n for c in ("hit", "new", "hit2")),
                *d.loc[d.sup, ["hit", "new", "hit2"]].mean(),
                *d[["len", "len2", "raw", "raw2", "oldrej", "rej", "rej2"]].mean(),
            ]
        ),
    )


def gates():
    R = 4000
    lower = lambda p: int(binom.isf(0.005, R, p)) + 1
    assert (lower(0.92), lower(0.04) - 1, lower(0.03), R - lower(0.97)) == (3724, 193, 150, 92)
    # |a| <= 1/6 by norm monotonicity, so the added fraction is <= K/(12z).
    bound = K / (12 * np.sqrt((K - 1) / 2))
    risk = (
        4 * binom.cdf(3723, R, 0.95)
        + 8 * binom.sf(193, R, 0.025)
        + 3 * binom.cdf(149, R, 0.05)
        + binom.sf(92, R, 0.01)
        + np.exp(-2 * R * (0.96 * 0.05 / bound) ** 2)
    )
    print("design joint pass >=", 1 - risk, "length bound", bound)
    risk = 0
    for k in ("rare", "rare_r", "trial_15b", "lowcontrol"):
        d, n = replay(k)
        rates = [d.hit2.sum() / n, d.above2.sum() / n, d.below2.sum() / n]
        miss = [binom.cdf(3723, R, rates[0]), *(binom.sf(193, R, v) for v in rates[1:])]
        if k == "lowcontrol":
            rates.append((sum(d.on) + n - len(d)) / n)
            miss.append(binom.sf(92, R, rates[-1]))
        else:
            rates.append(sum(d.hit2 & ~d.hit) / n)
            miss.append(binom.cdf(149, R, rates[-1]))
        if k == "rare":
            # Hoeffding on pilot resampling, count losses as zero excess
            length = np.r_[d.len2 - 1, np.zeros(n - len(d))]
            print("excess zero on loss, mean max", length.mean(), length.max())
            # threshold .25 * shown count
            x = np.r_[d.len2 - 1.25, np.zeros(n - len(d))]
            miss.append(np.exp(-2 * R * x.mean() ** 2 / np.ptp(x) ** 2))
        risk += sum(miss)
        print(
            k,
            "rates",
            np.round(rates, 7),
            "expected counts",
            np.round(R * np.array(rates), 2),
            "fail",
            np.array(miss),
            "hours",
            2 * R * d.seconds.mean() / 3600,
        )
    print("joint pass >=", 1 - risk)


with (p / "revision.txt").open("w", newline="") as f, redirect_stdout(f):
    print(
        "law N shown supported on above2 below2 all0 all1 all2 sup0 sup1 sup2 log1 log2 raw1 raw2 reject0 reject1 reject2"
    )
    for k in (
        ordinary + stress + " lowcontrol weak s31 s32 s34 s35 s36 s38 s50 s52 iid known".split()
    ):
        line(k, *replay(k))
    line("ordinary", pd.concat([replay(k)[0] for k in ordinary]), 2400)
    gates()
    print(
        "Oracle with true moments and current reference. Law, gain needed, gain achieved, oracle all."
    )
    for k in stress:
        d, n = replay(k)
        N, g, b, a = laws[k.split("_")[0]]

        def moment(j):
            return sum(
                h * (sign / (h * q)) ** j * (q * (1 - q) ** j + (1 - q) * (-q) ** j)
                for h, q, sign in [(g, a, 1), (1 - g, b, -1)]
            )

        v = moment(2)
        acc = moment(3) / (6 * np.sqrt(N) * v**1.5)
        s0 = np.sqrt(v / N)
        s = np.maximum(s0, d.se)
        q = t.ppf(0.975, d.ref.fillna(np.inf))
        y = np.log(d.psi / d.truth)
        hits = (y <= s * (q + max(0, -K * acc)) + d.margin) & (
            -y <= s * (q + max(0, K * acc)) + d.margin
        )
        print(
            k,
            *np.round(
                [
                    0.95 - d.hit.sum() / n,
                    (d.hit2.sum() - d.hit.sum()) / n,
                    (d.hit | ((2 * abs(acc) > s0) & hits)).sum() / n,
                ],
                6,
            ),
        )
