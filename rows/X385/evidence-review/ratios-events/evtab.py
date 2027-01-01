import sys, collections

t = collections.defaultdict(lambda: [0, 0])
for p in sys.argv[1:]:
    c = "-".join(p.split("/")[-1].split("-")[:2])
    for l in open(p):
        j, h, k, m, ok, cov = l.strip().split(",")
        g = (
            "failed"
            if not k.isdigit()
            else "no interval before"
            if ok == "0"
            else "no hit"
            if k == "0"
            else "all hits paid"
            if k == m
            else "some hit not paid"
        )
        t[c, h, g][0] += int(cov)
        t[c, h, g][1] += 1
for k, v in sorted(t.items()):
    print(*k, *v, round(v[0] / v[1], 3), sep=" | ")
