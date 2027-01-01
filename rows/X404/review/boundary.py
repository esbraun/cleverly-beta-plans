"""300 random arm pairs across the MOVER and skew boundary, units 1e-6 to 1e6."""
from common import *
from cleverly.inference import make_estimate
from cleverly.inference.results import linear_functional
rng=np.random.default_rng(404)
bad=0;c={}
for i in range(300):
    n=int(rng.choice([12,40,200])); r=rng.uniform(-.2,.95)
    u,v=rng.standard_t(4,size=(2,n))*.3; w=r*u+np.sqrt(1-r*r)*v
    arms={k:replace(make_estimate(k,p,ic-ic.mean(),n=n,scale="level",rule_widened=bool(i%2)),bounds=(0.,1.)) for k,p,ic in(("a",rng.uniform(.01,.99),u),("b",rng.uniform(.01,.99),w))}
    f=lambda d:linear_functional(arms,{"a":d,"b":-d},n=n,name="g",scale="difference",support_kind="restricted_mean_difference",own_target=True)
    d=float(10**rng.uniform(-6,6)); x,mx=all_of(f(1.),1); y,my=all_of(f(d),d)
    c[mx[0]]=c.get(mx[0],0)+1
    bad+= mx!=my or not np.allclose(x,y,rtol=2e-9,atol=2e-10,equal_nan=True)
print(c,'bad',bad)
