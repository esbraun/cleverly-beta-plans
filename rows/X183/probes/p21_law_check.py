"""Group A law check: generator output vs independent simulator (p20_structs), two-sample z."""
import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X183/probes")
from p20_structs import specs, call_generator
N = 300_000
S = specs()
worst = 0
for key, sp in S.items():
    if key == "biased_population":
        continue
    df, _ = call_generator(key, N, 12345)
    W = df[[c for c in df.columns if c.startswith("W")]].to_numpy()
    A = df["A"].to_numpy(); Y = df["Y"].to_numpy()
    D = df["Delta"].to_numpy() if "Delta" in df else None
    Z = df["Z"].to_numpy() if "Z" in df else None
    w, a, z, y, d = sp.simulate(N, np.random.default_rng(999))
    if d is not None:
        y = np.where(d == 1, y, np.nan)
    blk = sp.cluster or 1
    def stats(W, A, Y, D, Z):
        out = {"A": A, "A|W1>0": np.where(W[:, 0] > 0, A, np.nan),
               "Y|A1": np.where(A == 1, Y, np.nan), "Y|A0": np.where(A == 0, Y, np.nan),
               "Y^2|A1": np.where(A == 1, Y**2, np.nan), "Y*W1": Y * W[:, 0],
               "Y|A1,W1>0": np.where((A == 1) & (W[:, 0] > 0), Y, np.nan)}
        if D is not None:
            out["Delta"] = D; out["Delta|A1"] = np.where(A == 1, D, np.nan)
            out["Delta|W1>0"] = np.where(W[:, 0] > 0, D, np.nan)
        if Z is not None:
            out["Z"] = Z; out["Z|A1"] = np.where(A == 1, Z, np.nan)
            out["Y|A1,Z1"] = np.where((A == 1) & (Z == 1), Y, np.nan)
            out["Y|A0,Z0"] = np.where((A == 0) & (Z == 0), Y, np.nan)
        return out
    s1 = stats(W, A, Y, D, Z); s2 = stats(w[:, :sp.ncov], a, y, d, z)
    line = []
    kmax = 0
    for k in s1:
        def ms(v):
            ok = ~np.isnan(v)
            if blk > 1:  # cluster-robust SE of a ratio mean via block sums
                nb = len(v) // blk
                num = np.nansum(v[:nb * blk].reshape(nb, blk), 1); den = ok[:nb * blk].reshape(nb, blk).sum(1)
                m = num.sum() / den.sum()
                r = num - m * den
                return m, np.sqrt((r**2).sum()) / den.sum()
            return np.nanmean(v), np.nanstd(v) / np.sqrt(ok.sum())
        m1, e1 = ms(s1[k]); m2, e2 = ms(s2[k])
        zz = (m1 - m2) / np.hypot(e1, e2)
        kmax = max(kmax, abs(zz))
        line.append(f"{k}={m1:.4f}/{m2:.4f}(z={zz:+.1f})")
    worst = max(worst, kmax)
    print(f"{key}: max|z|={kmax:.2f}  " + "  ".join(line), flush=True)
print("overall max |z| =", round(worst, 2))
