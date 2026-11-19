import sys, time, gc, tracemalloc, cProfile, pstats, io
import numpy as np
sys.path.insert(0,'/tmp/claude-0/j2')
from tfix import make
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE, SDR, IPSI
from cleverly.interventions import Incremental

est, n, T, mode = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
surv = len(sys.argv) > 5 and sys.argv[5] == 'surv'
def go(nn):
    global T
    f, tv = make(nn, T, survival=surv)
    kw = dict(outcome_learner=GLM(family='binomial'), treatment_learner=LogisticRegression(max_iter=1000), n_folds=3, random_state=20261114, simultaneous=False, pseudo_learner=LinearRegression())
    cls = {'tmle': LTMLE, 'sdr': SDR, 'ipsi': IPSI}[est]
    reg = {'always': 1, 'never': 0} if est != 'ipsi' else {'double': Incremental(2.), 'half': Incremental(.5)}
    eng = cls(reg, **kw)
    out = [f"Y{t}" for t in range(1, T+1)] if surv else "Y"
    fk = dict(outcome=out, treatment=[f'A{t}' for t in range(1, T+1)], baseline=['W1', 'W2'], time_varying=tv)
    return eng, f, fk
T0=T; T=2; eng, f, fk = go(2000); eng.fit(f, **fk); T=T0
eng, f, fk = go(n); gc.collect()
if mode == 'mem':
    tracemalloc.start(); b = tracemalloc.get_traced_memory()[0]
if mode == 'prof': pr = cProfile.Profile(); pr.enable()
t0 = time.perf_counter(); r = eng.fit(f, **fk); el = time.perf_counter() - t0
if mode == 'prof': pr.disable()
print(f"{est} n={n} T={T} surv={surv} wall={el:.2f}s targets={len(r.estimates)}")
if mode == 'mem':
    cur, peak = tracemalloc.get_traced_memory(); gc.collect(); cur2 = tracemalloc.get_traced_memory()[0]
    print(f"  fit_peak={(peak-b)/2**20:.1f}MiB retained={(cur2-b)/2**20:.1f}MiB")
if mode == 'prof':
    pr.dump_stats(f'/tmp/claude-0/j2/{est}{T}{"s" if surv else ""}.pstats'); s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats('tottime').print_stats(25); print(s.getvalue()[-6000:])
