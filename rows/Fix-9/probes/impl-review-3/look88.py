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
name, n, r = "rounded_t3", 20000, 88
rng = np.random.default_rng([20261114, zlib.crc32(name.encode()), n, r])
a = np.round(rng.standard_t(3, n), 1)
b = new.default_density_bins(n)
e0, e1 = old.bin_edges(a, b), new.bin_edges(a, b)
diff = sorted(set(np.round(e0, 6)) ^ set(np.round(e1, 6)))
print("diff edges", diff)
lo, hi = min(diff) - 3, max(diff) + 3
for tag, e in (("old", e0), ("new", e1)):
    m = (e >= lo) & (e <= hi)
    z = e[m]; c = np.histogram(a, e)[0]
    idx = np.where(m)[0]
    print(tag, np.round(z, 3).tolist())
    print(tag, "counts", c[idx[0]:idx[-1]].tolist())
s = np.sort(a)
side = s[(s >= lo) & (s <= hi)]
u, k = np.unique(side, return_counts=True)
print("values", list(zip(u.tolist(), k.tolist())))
