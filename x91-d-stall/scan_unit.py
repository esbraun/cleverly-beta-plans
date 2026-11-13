import sys, warnings, json; warnings.simplefilter('ignore'); sys.path.insert(0, '.'); sys.path.insert(0, '/tmp/claude-0/sep')
import proto; proto.install()
import tests.unit.test_separable_effects_law as t
from cleverly.longitudinal import Separable
regs = {'a0': 0, 'a1': 1, 'sep': t.SEPARABLE, 'sep01': Separable(arms={'death': 1, 'relapse': 0}, first='death')}
four = sys.argv[1] == '4'
for s in range(int(sys.argv[2]), int(sys.argv[3])):
    kw = dict(n_folds=2, random_state=s)
    if four: kw['regimens'] = regs
    r = t._fit(**kw)
    print(json.dumps(dict(s=s, four=four, stats={k: list(v) if isinstance(v, tuple) else v for k, v in proto.STATS.items()})), flush=True)
