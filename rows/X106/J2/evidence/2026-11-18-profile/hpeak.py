import sys, gc, tracemalloc, linecache
sys.path.insert(0, '/tmp/claude-0/j2')
import peaks
from cleverly.longitudinal import hazard as H
peaks.run(500, 3, 1, 4, 8)
best = {'cur': 0, 'snap': None, 'where': None}
def probe(where):
    cur = tracemalloc.get_traced_memory()[0]
    if cur > best['cur']:
        best.update(cur=cur, snap=tracemalloc.take_snapshot(), where=where)
def wrap(name):
    f = getattr(H, name)
    def g(*a, **k):
        probe(name + ':in'); r = f(*a, **k); probe(name + ':out'); return r
    setattr(H, name, g)
for nm in ['_walk_scores', 'direction', 'walk_loss', 'influence', 'scores', '_rule_state', 'walk_curve', 'fit_hazards', 'target_regimens']:
    wrap(nm)
orig_moved = H.HazardState.moved
def moved(self, *a, **k):
    probe('moved:in'); r = orig_moved(self, *a, **k); probe('moved:out'); return r
H.HazardState.moved = moved
i = int(sys.argv[1])
n, T, J, p, U, rec = peaks.PEAKS[i] if hasattr(peaks, 'PEAKS') else None
tracemalloc.start(12)
peak, el = peaks.run(n, T, J, p, U)
print(f"fixture {i}: traced peak {peak:.1f} MB; best probe {best['cur']/1e6:.1f} MB at {best['where']}")
snap = best['snap'].filter_traces([tracemalloc.Filter(True, '*cleverly*')])
stats = best['snap'].statistics('traceback')
tot = 0
for s in stats[:14]:
    tot += s.size
    fr = [f for f in s.traceback if 'cleverly' in f.filename]
    desc = ' <- '.join(f"{f.filename.split('/')[-1]}:{f.lineno}" for f in fr[-5:][::-1])
    print(f"{s.size/1e6:8.1f} MB n={s.count:4d}  {desc}")
print('sum top', tot/1e6)
