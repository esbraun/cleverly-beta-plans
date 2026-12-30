"""The paired loading in the registered log-ratio draws: every one that dropped a direction, and the first 500 of each
paired group.  Distance from the span, and the score equation over its threshold.  argv: replay files"""
import sys, pickle, warnings, numpy as np
from concurrent.futures import ProcessPoolExecutor as P
warnings.simplefilter("ignore")
from cleverly import effect_curves as ec
from tests.studies import score_assessment_properties as pr
def one(key):
    fits, pairs, seen = [], [], []
    solve, make, call = ec._target_scores, ec._PairLoading, ec.score_assessment
    ec._target_scores = lambda *a, **k: fits.append((solve(*a, **k), a[1])) or fits[-1][0]
    ec._PairLoading = lambda *a: pairs.append(make(*a)) or pairs[-1]
    ec.score_assessment = lambda *a, **k: seen.append(call(*a, **k)) or seen[-1]
    try: pr._replicate(*key, pr._draw(*key))
    finally: ec._target_scores, ec._PairLoading, ec.score_assessment = solve, make, call
    out = []
    for (t, data), p, a in zip(fits, pairs, seen):
        out.append((t.span["reduced"], t.span["rank"], t.span["out_of_span"], ec._pair_outside(t.pooled, np.asarray(data.weights) / np.mean(data.weights), *p.risk),
            ec._numerator_score_ratio(t.pooled, p.risk[0][:, None] / p.size, p.risk[1][:, None] / p.size, data)))
    return key, out
if __name__ == "__main__":
    R = {}
    for f in sys.argv[1:]: R.update(pickle.load(open(f, "rb")))
    red = sorted(k for k, v in R.items() if v[1].get("reduced", 0) > 0 and k[0].startswith("paired"))
    some = [k for k in R if k[0].startswith("paired_crr") and k[1] < 500 and k not in set(red)]
    with P(4) as pool: got = dict(pool.map(one, red + some, chunksize=8))
    for name, keys in (("dropped a direction", red), ("full", some)):
        x = np.array([r for k in keys for r in got[k]])
        print(name, len(keys), "fits", len(x), "| distance percentiles 0 50 90 99 100", ["%.1e" % v for v in np.percentile(x[:, 3], [0, 50, 90, 99, 100])],
              "| over .003:", int((x[:, 3] > 3e-3).sum()), "over .01:", int((x[:, 3] > .01).sum()), "over .1:", int((x[:, 3] > .1).sum()), "| equation over threshold: max %.2g, count over 1: %d" % (x[:, 4].max(), (x[:, 4] > 1).sum()))
    pickle.dump(got, open("/tmp/o/pair_draws", "wb"))
