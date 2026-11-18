import sys, zlib, importlib.util
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle/src")
import cleverly.learners
def load(path, name):
    spec = importlib.util.spec_from_file_location(f"cleverly.learners.{name}", path)
    mod = importlib.util.module_from_spec(spec); mod.__package__ = "cleverly.learners"
    sys.modules[spec.name] = mod; spec.loader.exec_module(mod); return mod
S = "/tmp/claude-0/-home-user/57f9befc-800a-5908-bb6c-e39c6dfb5d8b/scratchpad"
old = load(f"{S}/old/src/cleverly/learners/density.py", "_o"); new = load(f"{S}/new/src/cleverly/learners/density.py", "_n")
for n, r in ((2000, 25), (20000, 55)):
    rng = np.random.default_rng([20261114, zlib.crc32(b"cauchy"), n, r])
    a = rng.standard_cauchy(n); b = new.default_density_bins(n)
    e0, e1 = old.bin_edges(a, b), new.bin_edges(a, b)
    d = sorted(set(np.round(e0, 6)) ^ set(np.round(e1, 6)))
    print(n, r, "diff edges", d)
    for tag, e in (("old", e0), ("new", e1)):
        c = np.histogram(a, e)[0]
        i = int(np.searchsorted(e, d[0])) 
        lo, hi = max(i - 4, 0), min(i + 4, len(c))
        print("  ", tag, np.round(e[lo:hi + 1], 2).tolist(), c[lo:hi].tolist())
