"""Descriptive screen. Each denominator includes unexposed panels."""
from collections import Counter
from check import sample, exposed, read, SDR, IPSI, LTMLE, np, process_time


def late(i, first=False):
    d = sample(i, first, rare=.1)
    r = np.random.default_rng([0xD417D933, 0xC5FB4701, i, 811245])
    d["late"] = True
    d["B"] = np.where(d.Y1, np.nan, (r.random(len(d)) < .1)*1.)
    return d


def empty(d):
    m = (d.A == 1) & (d.B == 1)
    return m.any() and not d.Y2[m].any() and d.Y1[d.A==1].sum() > 0


if __name__ == "__main__":
    start = process_time()
    for mode in ("last","hidden","early","late"):
        counts = Counter()
        keys = []
        for i in range(200):
            first, weighted = mode=="early", mode=="hidden"
            d = late(i) if mode=="late" else sample(i,first,weighted)
            if not (empty(d) if mode=="late" else exposed(d,first,weighted)):
                continue
            keys.append(i)
            for cls in ([SDR] if mode=="late" else [SDR,IPSI,LTMLE]):
                for drop in range(1+weighted):
                    x = d[d.wt>0].reset_index(drop=True) if drop else d
                    result = read(x,cls,len(keys)==1,tilt=cls is IPSI)
                    counts[cls.__name__,drop,result] += 1
        print(mode,len(keys),keys,counts,process_time()-start)
