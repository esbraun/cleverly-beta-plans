import sys; sys.path[:0]=["C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x27"]
import warnings; warnings.simplefilter("ignore")
from cleverly.utils.parallel import map_parallel
from tests.studies import crossfit_longitudinal_msm_properties as p
def one(r):
    try:
        p._fit_set_rows(("root_n_and_efficiency","n_1000","both_correct",r,1000,700,"discrete")); return None
    except Exception as e: return (r, type(e).__name__, str(e)[:160])
out=[x for x in map_parallel(one, [(r,) for r in range(2000)], n_jobs=int(sys.argv[1])) if x]
for x in out: print(x)
