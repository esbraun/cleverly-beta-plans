"""Run in a fresh interpreter. Only the extra libraries are simulated."""
import sys, warnings, threading
from pathlib import Path
import tests.unit.test_threads_per_fit as t
from cleverly.learners import _threads as u
from threadpoolctl import ThreadpoolController

class Pool:
    user_api = internal_api = "openmp"
    def __init__(self, name, initial):
        self.prefix = self.filepath = name
        self.initial, self.local = initial, threading.local()
    def get_num_threads(self):
        return getattr(self.local, "n", self.initial)
    def set_num_threads(self, n):
        self.local.n = n
    num_threads = property(get_num_threads)
    def info(self, **kw):
        return dict(num_threads=self.num_threads, user_api=self.user_api, prefix=self.prefix)

early, late = Pool("first", 6), Pool("late", 4)
visible = [early]
class Controller(ThreadpoolController):
    def __init__(self):
        self.lib_controllers = visible.copy()

def setup():
    u._ThreadpoolController = Controller
    u.refresh_thread_pools()
    u._controller()
    visible.append(late)
    sys.modules["torch"] = type(sys)("torch")
    t._Logged._note = lambda *_: None
    t._openmp = late.get_num_threads

def fit(limit=2, shift=.04, seed=0):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        est = t._tmle(Path("unused"), shift, threads_per_fit=limit, n_jobs=1)
        est.n_folds = 5
        r = est.fit(
            t._frame(seed=seed), outcome="Y", treatment="A", covariates=["W1","W2"]).single()
    return r, [x.category.__name__ for x in w]

if __name__ == "__main__":
    setup()
    for mode in ["stale","refresh"]:
        if mode == "refresh":
            u.refresh_thread_pools()
        seen = set()
        t._Logged._note = lambda _, step: seen.add((step,early.num_threads,late.num_threads))
        r,w = fit()
        print(mode,sorted(seen),late.num_threads,w)
        print(r.estimates["ate"])
        print(vars(r).keys())
