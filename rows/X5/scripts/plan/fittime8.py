"""Plan rev 8.1: CPU seconds of one engine fit of law S's truth cell (study learners, targeting
included) at n = 2000 and n = 8000, on the engine at 875a173.
Usage: PYTHONPATH=<cleverly-tmle at 875a173> python fittime8.py [fits]"""
import sys, time, warnings
warnings.simplefilter("ignore")
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static_pilot as pilot
fits = int(sys.argv[1]) if len(sys.argv) > 1 else 4
m = law.LAWS["S"]
for n in (2000, 8000):
    secs = []
    for r in range(fits):
        sample, fit = pilot.seeds("x5s-fittime", "S", "truth", r)
        data = law.mediation_data(m, m.draw(n, sample))
        t = time.process_time()
        law.engine(m, "truth", seed=fit).fit(data)
        secs.append(time.process_time() - t)
    print(f"S truth n={n}: {fits} fits, CPU s per fit mean {sum(secs) / fits:.2f} "
          f"(min {min(secs):.2f}, max {max(secs):.2f})")
