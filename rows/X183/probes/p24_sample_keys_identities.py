"""Group A: sample_* keys recomputed from the returned frame with the restated law; exact
identities; population keys invariant to n/seed; seed reproducibility; GENERATORS registry."""
import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X183/probes")
from p20_structs import specs, call_generator
import cleverly.datasets.synthetic as syn
S = specs()

def ins(sp, w, zv):
    q1, q0, g = sp.q(w, 1.0, zv), sp.q(w, 0.0, zv), sp.g(w)
    t = q1 - q0
    o = {"ey1": q1.mean(), "ey0": q0.mean(), "ate": t.mean(), "att": (g * t).sum() / g.sum(), "atc": ((1 - g) * t).sum() / (1 - g).sum()}
    if sp.family == "binomial":
        o["rr"] = o["ey1"] / o["ey0"]; od = lambda p: p / (1 - p); o["or"] = od(o["ey1"]) / od(o["ey0"])
    return o

worst_sample = worst_id = 0.0
for key, sp in S.items():
    if key == "biased_population":
        continue
    n = 3001
    df, tr = call_generator(key, n, 7)
    W = df[[c for c in df.columns if c.startswith("W")]].to_numpy()
    if sp.nlat > sp.ncov:  # clustered: hidden latent not in frame -> replay the documented RNG order
        rng = np.random.default_rng(7); lat = rng.normal(size=(n, sp.nlat))
        cl = np.repeat(np.arange((n + sp.cluster - 1) // sp.cluster), sp.cluster)[:n]
        lat[:, -1] = rng.normal(size=cl.max() + 1)[cl]
        assert np.allclose(lat[:, :sp.ncov], W), "RNG replay mismatch"
        assert np.array_equal(df["cluster"].to_numpy(), cl.astype(float))
        sizes = np.bincount(cl); W = lat
        note = f" (hidden latent replayed; cluster sizes {sizes.min()}..{sizes.max()}, last={sizes[-1]})"
    else:
        note = ""
    zv = 0.0 if sp.inter is not None else None
    mine = ins(sp, W, zv)
    gaps = {k: abs(tr["sample_" + k] - v) for k, v in mine.items()}
    worst_sample = max(worst_sample, max(gaps.values()))
    extra = set(k[7:] for k in tr if k.startswith("sample_")) ^ set(mine)
    # identities
    idg = [abs(tr["ate"] - (tr["ey1"] - tr["ey0"])), abs(tr["sample_ate"] - (tr["sample_ey1"] - tr["sample_ey0"]))]
    if "rr" in tr:
        od = lambda p: p / (1 - p)
        idg += [abs(tr["rr"] - tr["ey1"] / tr["ey0"]), abs(tr["or"] - od(tr["ey1"]) / od(tr["ey0"]))]
    worst_id = max(worst_id, max(idg))
    # invariance / reproducibility
    _, tr2 = call_generator(key, 517, 99)
    pop_var = max(abs(tr[k] - tr2[k]) for k in tr if not k.startswith("sample_"))
    df3, tr3 = call_generator(key, n, 7)
    repro = df3.equals(df) and tr3 == tr
    print(f"[{key}] max|sample_k - recomputed|={max(gaps.values()):.1e} keyset_diff={sorted(extra)} "
          f"identity_gap={max(idg):.1e} pop_key_change(n,seed)={pop_var:.1e} same_seed_reproducible={repro}{note}", flush=True)
print("worst sample gap", worst_sample, "worst identity gap", worst_id)

# GENERATORS registry
print("GENERATORS:", list(syn.GENERATORS), "available()==keys:", tuple(syn.GENERATORS) == tuple(syn.available()))
for name, f in syn.GENERATORS.items():
    df, tr = f(200, seed=1)
    ok = {"ate", "ey1", "ey0"} <= set(tr) and set(np.unique(df["A"])) <= {0.0, 1.0}
    print(f"  {name}: callable(n, seed) ok={ok} binaryA={set(np.unique(df['A']))}")
not_in = sorted(set(n for n in syn.__all__ if n.startswith("make_")) - {f.__name__ for f in syn.GENERATORS.values()})
print("make_* in __all__ but not in GENERATORS:", not_in)
