"""Review 4: the IPSI pass distribution under the engine's relative stopping rule
(|score| / mean(|h|) per column at 1e-10, fluctuation/_score.py:158) instead of the pilot's
absolute 1e-10 bar, on the draws of the plan's gap_maxpass.txt (seed 31), cap 2,000.
Usage: r4_relrule.py <n> <t> [R] [seed]"""
import sys, inspect, numpy as np
sys.path.insert(0, "../plan")
import ownsd, pop
src = inspect.getsource(ownsd.ipsi_est)
old = "        if max(np.max(np.abs(x)) for x in s) < 1e-10:\n"
assert old in src
new = ("        sc = [np.mean(np.abs(gcols(G, UB)), 0), np.mean(np.abs(ucols(G)), 0), np.mean(np.abs(obs_b(G, Q)), 0)]\n"
       "        if hasZ:\n            sc.append(np.mean(np.abs(qcols(G)), 0))\n"
       "        if max(np.max(np.abs(x) / np.maximum(c, 1e-300)) for x, c in zip(s, sc)) < 1e-10:\n")
src = src.replace(old, new).replace("max_pass=int(os.environ.get(\"OWN_MAXPASS\", \"500\"))", "max_pass=2000")
ns = vars(ownsd); exec(src, ns); rel_est = ns["ipsi_est"]
n, t = int(sys.argv[1]), float(sys.argv[2]); R = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 31
ownsd.N = n; ownsd.BOUND = 5 / (np.sqrt(n) * np.log(n)); F = ownsd.LawF("S")
rng = np.random.default_rng(seed); its = {0.0: [], t: []}; fail = 0
for r in range(R):
    d = F.draw(n, rng)
    for tt in ((0.0, t) if t else (0.0,)):
        nu = F.truth_arrays(d)
        if tt:
            nu["G"] = ownsd.ex(ownsd.lg(nu["G"]) - tt * 2 * d["W1"] * d["W2"])
        try:
            with np.errstate(all="ignore"):
                _, it = rel_est(d, nu, "pc", True)
            its[tt].append(it)
        except np.linalg.LinAlgError:
            fail += 1
for tt, v in its.items():
    i = np.array(v)
    print(f"relative rule n={n} t={tt} R={R} seed={seed}: passes median {np.median(i):.0f} p90 {np.quantile(i,.9):.0f} "
          f"p99 {np.quantile(i,.99):.0f} max {i.max()} >=20 {np.mean(i>=20):.3f} at cap(2000) {np.sum(i>=1999)} failed {fail}", flush=True)
