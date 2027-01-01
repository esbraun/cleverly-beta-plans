"""Read aggregate results only. Time an unregistered learner check."""
from pathlib import Path
from hashlib import sha256
from time import process_time
import csv
import numpy as np
from scipy.special import expit
from cleverly.learners import ParametricMechanism
root=Path('tmle/tests/canonical')
for suffix,n,r,k in [('',5,800,41),('_crossfit',5,1200,32),('_extensions',11,1600,73)]:
    d=root/('ctmle_oat_per_arm_parametric'+suffix)
    digest=sha256((d/'manifest.json').read_bytes()).hexdigest()
    assert digest in (root/'recorded-before.md').read_text()
    primary=list(csv.DictReader((d/'summary.csv').open()))
    properties=list(csv.DictReader((d/'properties.csv').open()))
    assert len(primary)==n and all(int(a['replicates'])==r for a in primary)
    assert len(properties)==k and all(float(a['failed_replicates'])==0 for a in properties)
    print(d.name,digest,n*r,k)
start=process_time()
x=np.random.default_rng(3790261).normal(size=400)
q=expit(-9+.1*x)
f=ParametricMechanism().fit(q,expit(x))
assert max(abs(f.predict(q)-expit(x)))<1e-10
print('learner smoke CPU seconds',process_time()-start)
