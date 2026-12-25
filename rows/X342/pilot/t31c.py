import sys,warnings; warnings.simplefilter('ignore'); sys.path.insert(0,'.')
from tests.studies import known_mechanism_properties as K
f=K.law.sample(3000,3)
for est in (("ate",),("ate","ey1","ey0","rr","or"),("ate","ey1","ey0","rr","or","att","atc")):
    r=K.fit_cleverly(f,outcome="wrong",estimands=est,n_bootstrap=200,random_state=5)
    print({n:(r[n].bootstrap.support.label[:4], round(r[n].bootstrap.ci[0],6)) for n in est}, r["ate"].bootstrap.support.reason[:160])
