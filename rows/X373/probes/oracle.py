from repro import *
import prototype as proto
import numpy as np

setup()
for mode in ["stale","truth","candidate","refresh"]:
    if mode=="candidate":
        proto.install()
    if mode=="refresh":
        u.refresh_thread_pools()
    t._openmp = (lambda: 2) if mode=="truth" else late.get_num_threads
    seen = set()
    t._Logged._note = lambda _, step: seen.add((step,early.num_threads,late.num_threads))
    r,w = fit()
    e = r.estimates["ate"]
    values = np.r_[e.psi,e.variance,e.ci,e.influence_curve]
    print(mode,sorted(seen),values[:4],e.support.label,w)
    assert (early.num_threads,late.num_threads)==(6,4)
    if mode=="stale": old=values
    if mode=="truth":
        target=values
        assert abs(old[0]-target[0])>.01
    if mode in ("candidate","refresh"):
        np.testing.assert_array_equal(values,target)
        assert {pair[1:] for pair in seen}=={(2,2)}
