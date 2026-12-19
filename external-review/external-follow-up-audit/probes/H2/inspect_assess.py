"""Locate repeated work in the default battery. Profile counts, not a benchmark."""
from pathlib import Path
import cProfile
import pstats
import sys
# Same seeded problem and instrumented learner classes as the timing probe.
point = Path(__file__).resolve().parents[1] / "H1" / "point.py"
sys.argv = [str(point), '10000', '100']
source = point.read_text(encoding="utf-8").split('for i in range(4):')[0]
exec(compile(source, str(point), "exec"))
counts = []
learner = 0
s = cl.CausalStudy(f, design=cl.PointTreatment(outcome='y', treatment='a', adjustment=tuple(cols)))
r = s.identify(cl.ATE(reference=0)).estimate(**params)
print("Initial fits, expect 4", len(counts))
counts.clear()
profile = cProfile.Profile()
profile.runcall(r.assess)
print("New learner fits, expect 0", len(counts))
pstats.Stats(profile).strip_dirs().sort_stats("cumulative").print_stats(32)
