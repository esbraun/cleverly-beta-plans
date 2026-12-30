from read import read, interior
import sys

for name in sys.argv[1:]:
    d = read(name)
    assert not d.duplicated(["seed", "t"]).any()
    a = interior(d)
    b = a[(a.m > 0) & (a.m < 20)]
    print(
        name,
        "N",
        d.seed.nunique(),
        "S",
        len(d[(d.label == "supported") & d.lo.notna()]),
        "I",
        len(a),
        "I hits",
        a.hit.sum(),
        "I fits",
        a.seed.nunique(),
        "thin",
        len(b),
        "hits",
        b.hit.sum(),
        "fits",
        b.seed.nunique(),
        "m=0",
        sum(a.m == 0),
    )
    if "alerts" in d:
        print(d[d.t == 1].alerts.value_counts().to_dict())
