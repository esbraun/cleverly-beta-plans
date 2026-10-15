import sys; sys.path.insert(0,'.')
from sklearn.dummy import DummyClassifier
from tests.unit import test_sequential_baselines_declared as T
f=T.law.frame()
for v in T.VARIANTS:
    r=T._fit(v,f,declare=T.law.declared(),censoring_learner=DummyClassifier(strategy='prior'))
    print(v,{k:round(r.psi(f'ey_regimen[{k}]')-t,5) for k,t in T.TRUTH.items()})
# positional read: declare columns in sorted-label order mapping
pos={f"A{n}":{lvl:f"p{n}_{T.law.LEVELS[i]}" for i,lvl in enumerate(sorted(T.law.LEVELS))} for n in (1,2)}
for v in T.VARIANTS:
    r=T._fit(v,f,declare=pos)
    print('positional',v,{k:round(r.psi(f'ey_regimen[{k}]')-t,5) for k,t in T.TRUTH.items()})
