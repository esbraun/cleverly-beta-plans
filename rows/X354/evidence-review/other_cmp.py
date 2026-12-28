"""Compare two outputs of other_studies.py."""
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3]); assert a.keys() == b.keys(); same = 0
for k in a:
    if isinstance(a[k], list) or isinstance(b[k], list): assert a[k] == b[k], (k, a[k], b[k]); print("refused in both:", k); continue
    num = [n for n in a[k]["est"] if [a[k]["est"][n][i] for i in (0, 1, 2, 4, 5)] != [b[k]["est"][n][i] for i in (0, 1, 2, 4, 5)]]
    w = a[k]["widths"] != b[k]["widths"]
    if not num and not w and a[k] == b[k]: same += 1; continue
    x = {(tuple(r[:6]), r[6]) for c in a[k]["widths"] for r in c[2]}; y = {(tuple(r[:6]), r[6]) for c in b[k]["widths"] for r in c[2]}
    dx, dy = {(r[0][0], r[0][4], r[1]) for r in x - y}, {(r[0][0], r[0][4], r[1]) for r in y - x}
    print("differs:", k, "| numbers or labels:", num, "| (role, visit, columns)", sorted(dx), "->", sorted(dy), "| unread", {c[0] for c in a[k]["widths"]}, {c[0] for c in b[k]["widths"]}, "row", {c[1] for c in b[k]["widths"]})
print("identical:", same, "of", len(a))
