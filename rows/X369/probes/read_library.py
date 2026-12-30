"""Summary of library_ties.py: python read_library.py <folder of parts named version-law-clusters-seed.txt>"""
import sys, glob, collections, numpy as np
from scipy.stats import t
parts = collections.defaultdict(list)
for p in sorted(glob.glob(sys.argv[1] + "/*.txt")):
    v, law, J, seed = p.rsplit("/", 1)[1][:-4].split("-"); parts[law, int(J), v].append(np.loadtxt(p, ndmin=2))
print("law clusters version samples | SD | default SE/SD coverage | jackknife SE/SD coverage, largest SE/SD | fits with a failed refit")
for (law, J, v), x in sorted(parts.items()):
    r = np.concatenate(x); q = np.where(r[:, 1] > 0, t.ppf(.975, np.maximum(r[:, 1], 1)), 1.95996); sd = r[:, 0].std()
    # main has few samples: its ratios use the SD of the held run of the same law, which has the same errors
    if (law, J, "held") in parts: sd = np.concatenate(parts[law, J, "held"])[:, 0].std()
    c = lambda i: f"{r[:, i].mean() / sd:.3f} {(abs(r[:, 0]) < q * r[:, i]).mean():.4f}"
    print(f"{law:9}{J:4} {v} {len(r):5} | {sd:.4f} | {c(2)} | {c(3)}, {r[:, 3].max() / sd:.1f} | {(r[:, 4] > 0).sum()}")
