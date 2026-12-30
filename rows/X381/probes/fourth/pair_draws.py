"""The paired loading in every registered draw that dropped a direction.  What a dropped direction leaves out of the paired row: its size, and its error over the row's.  argv: replay files"""
import sys, pickle, warnings, numpy as np
from concurrent.futures import ProcessPoolExecutor as P
warnings.simplefilter("ignore")
from cleverly import effect_curves as ec
from tests.studies import score_assessment_properties as pr
LOST = ec._pair_lost
def one(key):
    lost = []
    ec._pair_lost = lambda *a: lost.append(LOST(*a)) or lost[-1]
    try: pr._replicate(*key, pr._draw(*key))
    finally: ec._pair_lost = LOST
    return lost
if __name__ == "__main__":
    R = {}
    for f in sys.argv[1:]: R.update(pickle.load(open(f, "rb")))
    red = sorted(k for k, v in R.items() if v[1].get("reduced", 0) > 0 and k[0].startswith("paired"))
    with P(4) as pool: got = list(pool.map(one, red, chunksize=8))
    x = np.array([r for lost in got for r in lost])
    print("draws that dropped a direction", len(red), "| read", len(x), "| fits not read", sum(not lost for lost in got))
    for j, (name, bound) in enumerate((("size", ec._PAIR_OUTSIDE_BOUND), ("error", ec._PAIR_ERROR_BOUND))):
        print(name, "percentiles 0 50 90 99 100", ["%.1e" % v for v in np.percentile(x[:, j], [0, 50, 90, 99, 100])], "bound", bound, "beyond it", int((x[:, j] > bound).sum()))
