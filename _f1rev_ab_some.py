import sys
sys.argv = ["x", "compare", "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1"]
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-beta-plans")
import numpy as np
import _f1_ab as ab
want = {"categorical-crossfit", "clustered-crossfit", "survival", "competing-crossfit"}
for name, run in ab.subjects():
    if name not in want:
        continue
    arrays = ab.arrays_of(run())
    saved = np.load(ab.OUT / f"{name}.npz")
    same = set(saved.files) == set(arrays) and all(np.array_equal(saved[k], arrays[k], equal_nan=True) for k in arrays)
    print(name, "EQUAL" if same else "DIFF", len(arrays))
