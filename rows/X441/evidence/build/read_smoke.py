from tests.studies import x441 as s
import pickle
from pathlib import Path
import numpy as np
import sys
p=s.plan(True)
values={t:(t,v,f) for i in range(1,9) for t,v,f in pickle.loads(Path(f'../smoke{i}').read_bytes())}
checked=s.read(p,(values[t] for t in p.tasks))
assert len(checked.rows)==976 and not s.report(p,checked,Path(sys.argv[1]))
times=np.loadtxt('../smoke.log')
means=np.array([times[times[:,1]==j,4].mean() for j in range(7)])
print('smoke only', len(values),len(checked.rows),'withheld',checked.rows.withheld.sum())
print('CPU seconds per fit',means)
print('total CPU hours',means @ s.SIZES /3600)
print('per shard',means @ s.SIZES /28800)
