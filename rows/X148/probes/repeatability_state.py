"""Fixed random_state repeats bit for bit; rcParams and thread pools untouched; repeat surfaces."""
import sys, warnings, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
import matplotlib; matplotlib.use("Agg")
import matplotlib as mpl
from threadpoolctl import threadpool_info
from tests.unit.test_plotting_result_matrix import FAMILIES
warnings.simplefilter("ignore")
fams = sys.argv[1:] or ["point_tmle_repeats", "ltmle_repeats", "continuous_survival", "mediation_interventional", "dose_response", "riesz_point_direct"]
rc0 = dict(mpl.rcParams); tp0 = [(i["internal_api"], i["num_threads"]) for i in threadpool_info()]
for name in fams:
    a, b = FAMILIES[name](), FAMILIES[name]()
    fa, fb = a.to_frame(), b.to_frame()
    same = fa.equals(fb)
    print(name, "bit-for-bit to_frame:", same, "summary:", str(a.summary()) == str(b.summary()))
print("rcParams unchanged:", dict(mpl.rcParams) == rc0)
print("thread pools unchanged:", [(i["internal_api"], i["num_threads"]) for i in threadpool_info()] == tp0)
r = FAMILIES["point_tmle_repeats"]()
print("n_repeats", r.n_repeats, "repeat_spread", r.repeat_spread() if callable(r.repeat_spread) else r.repeat_spread)
print("se_without_displacement", r.se_without_displacement)
print("ate se", r["ate"].std_error)
print("influence_frame", r.influence_frame().shape if callable(r.influence_frame) else r.influence_frame.shape)
print("estimand_floors", r.estimand_floors, r.estimand_floor_reasons)
