import sys, numpy as np
a, b = np.load(sys.argv[1]), np.load(sys.argv[2])
assert sorted(a.files) == sorted(b.files), (a.files, b.files)
for k in a.files:
    same = a[k].tobytes() == b[k].tobytes() and a[k].shape == b[k].shape
    print(k, a[k].shape, "identical" if same else "DIFFERENT")
    assert same
print("Q-eq: all identical")
