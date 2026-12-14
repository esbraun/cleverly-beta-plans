import re, sys
root = "/home/user/cleverly-tmle/src/cleverly/"
for arg in sys.argv[1:]:
    row, loc = arg.split("=")
    f, ln = loc.rsplit(":", 1); ln = int(ln)
    L = open(root + f).read().splitlines()
    lo, hi = max(0, ln - 25), min(len(L), ln + 15)
    seg = L[lo:hi]
    codes = []
    for i, s in enumerate(seg):
        for m in re.findall(r"RefusalReason\.([A-Z_]+)|raise (\w+Error)|(\w+Error)\(|_invalid\(|(_gap|_redirect)\w*\(", s):
            codes.append((lo + i + 1, [x for x in m if x]))
    print(row, loc, codes[-8:])
