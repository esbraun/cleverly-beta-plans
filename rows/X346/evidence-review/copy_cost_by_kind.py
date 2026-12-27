"""Share of the settings copy in one refit of each capability-sweep kind. From the root of a checkout with the
prototype: PYTHONPATH=src:. python copy_cost_by_kind.py [loop]   ("loop": all refits share one copy)."""
import contextlib, sys, time, warnings; warnings.simplefilter("ignore")
import cleverly.learners._settled as T
import tests.unit._capability_sweep_support as S
spent, original = [], T.settled
def timed(*a, **k):
    t = time.perf_counter(); out = original(*a, **k); spent.append(time.perf_counter() - t); return out
T.settled = timed
rows = []
for kind in S.KINDS:
    try:
        r = S.KINDS[kind].fit(); refit = r.estimator.refit; kw = {"random_state": 0} if type(r.estimator).__name__ == "ContinuousSurvivalTMLE" else {}
        with T.already_settled({}) if "loop" in sys.argv else contextlib.nullcontext():
            refit(r.data, **kw); best = (9.0, 0.0)
            for _ in range(3):
                spent.clear(); t = time.perf_counter(); refit(r.data, **kw); best = min(best, (time.perf_counter() - t, sum(spent)))
        rows.append((100 * best[1] / best[0], best[1] * 1e3, best[0] * 1e3, kind, r.data.n))
    except Exception: pass  # keeps no refittable estimator
rows.sort(reverse=True); print(len(rows), "kinds refit; copy above 1% of the refit in", sum(r[0] > 1 for r in rows))
for r in rows[:10]: print("%.2f%%  copy %.3f ms  refit %.2f ms  %s n=%d" % r)
