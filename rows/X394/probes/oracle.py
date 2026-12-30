from itertools import permutations
from time import process_time
from reproduce import make, name, f, cols, warnings

def clash(labels, ref):
    return any(a != ref and f"{a} vs {ref}" in labels for a in labels)

if __name__ == "__main__":
    warnings.simplefilter("ignore")
    start = process_time()
    hits = total = 0
    for labels in permutations(("a","b","a vs b","b vs a","a vs b vs a","a vs a"),3):
        for ref in labels:
            coords = [(a,None) for a in labels]+[(a,ref) for a in labels if a!=ref]
            keys = [a if b is None else " vs ".join((a,b)) for a,b in coords]
            bad = len(set(keys)) < len(coords)
            assert bad == clash(labels,ref)
            hits += bad
            total += 1
    print(hits,total)
    r = make().fit(f, **cols)
    oracle = make("switch").fit(f, **cols)
    ok = 0
    for alias, key in oracle.restricted_index.items():
        a,b,c,t,m = key
        want = oracle.estimates[alias]
        k = alias.replace("switch",name)
        have = r.estimates[k]
        ok += abs(have.psi-want.psi)<1e-12 and have.scale==want.scale
        got = getattr(r,m)(name if a=="switch" else a,t,versus=b)
        assert (got.psi,got.ci,got.support.label)==(want.psi,want.ci,want.support.label)
    print(ok, len(oracle.restricted_index), process_time()-start)
