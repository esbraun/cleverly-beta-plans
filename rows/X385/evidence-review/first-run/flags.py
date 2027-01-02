"""Which registered draws of a cell lose their interval to the rule.

The status reads the rows, the outcome and the fold rules. The covariance between folds only adds
to the variance, and the truth is not read, so both are left out. "check" compares with the full
fits of the first 400 draws."""
import json, os, sys, time, warnings
os.environ["OMP_NUM_THREADS"] = "1"
warnings.filterwarnings("ignore")
from multiprocessing import Pool
from tests.studies import _learned_regimen_fold_covariance_law as law
from tests.studies import learned_regimen_fold_covariance as S
from tests.studies import learned_regimen_fold_covariance_properties as P
_own = law.LearnedRegimen
law.LearnedRegimen = law.three.LearnedRegimen = lambda **_: _own(fold_covariance=False)

def one(a):
    c, i = a
    k = (c, i, S.CELLS[c].draws, S.STUDY)
    with law.ExitStack() as stack:
        two = law.configure(c, stack)
        try:
            _, r = law.fit(c, two, *P._seeds(k), frame=law.sample(c, P._seeds(k)[0]))
        except (law.CapabilityError, law.DataError, law.LongitudinalError) as e:
            return c, i, "refused " + type(e).__name__
        return c, i, r[two.ESTIMAND].inference

if __name__ == "__main__":
    out = sys.argv[1]
    jobs = []
    for w in sys.argv[2:]:
        c, lo, hi = w.split(":")
        jobs += [(c, i) for i in range(int(lo), int(hi) if hi else S.CELLS[c].draws)]
    done = set()
    if os.path.exists(out):
        done = {tuple(json.loads(l)[:2]) for l in open(out) if l.endswith("\n")}
    jobs = [j for j in jobs if j not in done]
    t = time.time()
    with Pool(int(os.environ.get("W", 4))) as p, open(out, "a") as f:
        for n, r in enumerate(p.imap_unordered(one, jobs, chunksize=8)):
            f.write(json.dumps(r) + "\n")
            if n % 400 == 0:
                f.flush()
    print(len(jobs), time.time() - t)
