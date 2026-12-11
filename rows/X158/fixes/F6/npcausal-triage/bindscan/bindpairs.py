"""Per-acceptance-pair cap binding and paired bias/RMSE against truth, from bind150.jsonl."""
import collections, json, re, sys
import numpy as np
import truths as T

rows = [json.loads(l) for l in open(sys.argv[1])]
rows = [r for r in rows if "refused" not in r]
acc = {}
for line in open(sys.argv[2]):
    m = re.match(r"\s+(\S+) \(([^)]*)\): (.*?); supported (\d+)/(\d+).*coverage ([0-9.]+) \(([0-9.]+)\)", line)
    if m:
        acc[(m.group(1), m.group(2))] = (float(m.group(6)), float(m.group(7)), m.group(3))

def key(r):
    st = "" if r["stratum"] is None else f", {r['stratum']}"
    return (r["cell"], f"{r['h']}, {r['a0']}{st}")

per = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in rows:
    if r["below"]:
        continue
    s = per[key(r)]
    s[0] += 1
    if r["capped"] > 0:
        s[1] += 1
        s[2] += r["cov"] and not r["cov_off"]
        s[3] += r["cov_off"] and not r["cov"]
print("PER ACCEPTANCE PAIR (scan: supported fits of 150 seeds; pairs with any binding)")
print("cell | pair | supported | binding | share | miss->cover | cover->miss | shift | acceptance cov (MCSE) | projected | acceptance verdict")
for k in sorted(per):
    n, b, gain, lose = per[k]
    if b == 0:
        continue
    shift = (gain - lose) / n
    a = acc.get(k)
    acov = f"{a[0]:.3f} ({a[1]:.4f})" if a else "n/a"
    proj = f"{a[0] + shift:.3f}" if a else "n/a"
    print(f"{k[0]} | ({k[1]}) | {n} | {b} | {b/n:.0%} | {gain} | {lose} | {shift:+.3f} | {acov} | {proj} | {a[2] if a else ''}")

print()
print("NEAR-BOUNDARY PAIRS (finding = coverage + 2 MCSE < 0.92)")
for k in [("alarm-a-2000", "0.8, 3.88"), ("alarm-a-2000", "1.2, 3.8"), ("alarm-a-2000", "1.2, 3.88"),
          ("alarm-a-4000", "1.2, 4.05"), ("twin", "0.8, 4.0")]:
    n, b, gain, lose = per.get(k, [0, 0, 0, 0])
    a = acc[k]
    need = a[0] - (0.92 - 2 * a[1])
    print(f"{k}: acc {a[0]:.3f} ({a[1]:.4f}); finding needs a drop of {need:.3f}; scan supported {n}, binding {b}, net flips {gain - lose:+d}")

print()
print("BIAS AND RMSE AGAINST TRUTH, binding supported fits, cap on vs off (units: each fit's capped SE)")
print("cell | fits | bias/SE on | bias/SE off | RMSE on/off | mean move toward truth / SE (t)")
by = collections.defaultdict(list)
for r in rows:
    if r["below"] or r["capped"] == 0:
        continue
    t = T.truth(r["cell"], r["h"], r["a0"], r["stratum"])
    by[r["cell"]].append((r["psi"] - t, r["psi_off"] - t, r["se"], r["seed"]))
for c in sorted(by):
    d = np.array([x[:3] for x in by[c]])
    on, off, se = d[:, 0] / d[:, 2], d[:, 1] / d[:, 2], d[:, 2]
    toward = (np.abs(off) - np.abs(on))
    seeds = len({x[3] for x in by[c]})
    tt = toward.mean() / (toward.std(ddof=1) / np.sqrt(len(toward)))
    rmse = np.sqrt(np.mean(d[:, 0] ** 2)) / np.sqrt(np.mean(d[:, 1] ** 2))
    print(f"{c} | {len(d)} ({seeds} seeds) | {on.mean():+.2f} | {off.mean():+.2f} | {rmse:.2f} | {toward.mean():+.2f} (t={tt:.1f})")

print()
print("SEED-CLUSTERED move toward truth (mean over seeds of per-seed mean)")
for c in sorted(by):
    s = collections.defaultdict(list)
    for on, off, se, seed in by[c]:
        s[seed].append((abs(off) - abs(on)) / se)
    m = np.array([np.mean(v) for v in s.values()])
    print(f"{c} | {len(m)} seeds | {m.mean():+.2f} (t={m.mean() / (m.std(ddof=1) / np.sqrt(len(m))):.1f})")
