"""Usage: ordinary_compare.py <base.pkl> <changed.pkl>."""
import sys, pickle, collections
a, b = (pickle.load(open(p, "rb")) for p in sys.argv[1:3])
c = collections.Counter()
for k in a:
    kind = "both fit, bit-identical" if a[k] == b[k] else "both fit, different" if not isinstance(a[k], str) and not isinstance(b[k], str) else "refused in both, other text" if isinstance(a[k], str) and isinstance(b[k], str) else "newly refused" if isinstance(b[k], str) else "newly fitted"
    if isinstance(a[k], str) and a[k] == b[k]: kind = "refused in both"
    c[k[0], k[2], k[3], k[4], kind] += 1
for k, n in sorted(c.items(), key=str): print(*k, n)
odd = [k for k in b if k[2] == "kept" and k[4] == 1 and isinstance(b[k], str) != isinstance(b[(k[0], k[1], "removed", *k[3:])], str)]
print("changed checkout, in sample: kept and removed disagree on refusal in", len(odd), odd[:3])
for k in list(k for k in a if not isinstance(a[k], str) and isinstance(b[k], str))[:4]: print(k, b[k])
