import sys, warnings, psutil
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9")
from cases import build
me = psutil.Process()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    build(dict(est="sdr", T=2, R=2, folds=3, H=1, n_jobs=2), 2000)[1]()
for c in me.children(recursive=True):
    try: print(c.pid, c.name(), round(c.memory_info().rss / 2**20), "MiB RSS", round(c.memory_full_info().uss / 2**20), "MiB USS")
    except psutil.Error as e: print(e)
