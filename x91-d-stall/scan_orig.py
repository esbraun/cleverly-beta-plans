import sys, warnings, json; warnings.simplefilter('ignore'); sys.path.insert(0, '.')
import tests.unit.test_separable_effects_law as t
from cleverly.longitudinal import Separable
regs = {'a0': 0, 'a1': 1, 'sep': t.SEPARABLE, 'sep01': Separable(arms={'death': 1, 'relapse': 0}, first='death')}
for s in range(int(sys.argv[1]), int(sys.argv[2])):
    r = t._fit(n_folds=2, random_state=s, regimens=regs); rec = r.fits[next(iter(r.fits))].hazard
    print(s, rec.converged, rec.failure, rec.trace[-1], flush=True)
