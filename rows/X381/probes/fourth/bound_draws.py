"""The draws of the full replay whose result the bound on the distance could change.

The replay ran at 1e-3 and the trial now has 3e-3.  A fit that never uses the fallback does not read
the bound, and a fit that passed with one direction dropped passes at a larger bound too.  Only a fit
that dropped two could now stop at one.  Refits each of these at both bounds.  argv: replay files"""
import sys, pickle, warnings
from concurrent.futures import ProcessPoolExecutor
warnings.simplefilter("ignore")
from cleverly import effect_curves as ec
from tests.studies import score_assessment_properties as pr


def one(key):
    out = []
    span, shipped, solve = [], ec.score_assessment, ec.arm_span_basis

    def spy(*a, **k):
        r = shipped(*a, **k)
        span.append(dict(r.span))
        return r

    ec.score_assessment = spy
    for bound in (1e-3, 3e-3):
        last = {}

        def basis(a, b, rank=None):
            r = solve(a, b, rank)
            if rank is not None:
                last[rank] = r[2]
            return r

        ec.arm_span_basis, ec._REDUCED_SPAN_BOUND = basis, bound
        try:
            rows = pr._replicate(*key, pr._draw(*key))[0]
            out.append((span[-1]["reduced"], span[-1]["out_of_span"], dict(last), [(r["estimate"], r["std_error"]) for r in rows]))
        except Exception as x:
            out.append((None, str(x)[-90:], dict(last), None))
    ec.score_assessment, ec.arm_span_basis = shipped, solve
    return key, out


if __name__ == "__main__":
    R = {}
    for f in sys.argv[1:]:
        R.update(pickle.load(open(f, "rb")))
    red = {k: v[1] for k, v in R.items() if v[1].get("reduced", 0) > 0}
    print(len(R), "refits;", len(red), "with a dropped direction")
    print("distance above 1e-3:", [(k, v["out_of_span"]) for k, v in red.items() if v["out_of_span"] > 1e-3])
    print("largest distance of the others: %.2e" % max(v["out_of_span"] for v in red.values() if v["out_of_span"] <= 1e-3))
    two = sorted(k for k, v in red.items() if v["reduced"] == 2)
    print(len(two), "dropped two")
    with ProcessPoolExecutor(4) as pool:
        for key, (a, b) in pool.map(one, two):
            same = a[3] is not None and a[3] == b[3]
            print(key, "at 1e-3:", a[0], a[1], "| at 3e-3:", b[0], b[1], "| last distance by rank at 3e-3:", {k: float("%.1e" % d) for k, d in b[2].items()}, "| rows equal:", same)
