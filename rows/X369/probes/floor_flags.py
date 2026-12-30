"""Refits that did not converge in fits of the registered study few_cluster_floor_ltmle, whose arm C is the jackknife.
Its own seeds, first draws of each cell. Run in cleverly-tmle: PYTHONPATH=src:. python floor_flags.py <draws> [<sizes>]"""
import sys, warnings; warnings.filterwarnings("ignore")
from cleverly.longitudinal import LTMLE
from tests.studies import few_cluster_floor_ltmle as S
flags = []; true = LTMLE.refit
def refit(self, *a, **k):
    r = true(self, *a, **k); flags.append(not r.converged); return r
LTMLE.refit = refit
for sizes, J in S.grid():
    if J not in S.jackknife_counts() or sizes not in (sys.argv[2:] or [sizes]): continue
    flags.clear(); full = 0
    for i in range(int(sys.argv[1])):
        frame, _ = S.draw(sizes, J, S.draw_seed(sizes, J, i))
        try: S.fit_estimate(frame, J, cluster_variance="jackknife")
        except Exception as error: full += 1
    print(sizes, J, "refits", len(flags), "not converged", sum(flags), "fits that raised", full, flush=True)
