"""Random designs whose paired SE cancels (up to a shift of a few outcomes), with a lost part of random size.
Every kept fit that dropped a direction is compared with a fit that keeps it (span cut 1e-14), and with the same
fit after the second score is replaced by the nearest exact linear copy (what 16 roundings of input can do)."""
from lib import *
import cleverly._pooled_targeting as pt
seed0=int(sys.argv[1]); scale=sys.argv[2]
raw=ec._pair_lost; seen=[]
import inspect
ns=vars(ec).copy(); exec(inspect.getsource(raw).replace('if own <= _PAIR_ROUNDING:','global OWN; OWN=own\n    if own==0:'),ns)
def spy(*x):
    r=raw(*x); u=ns['_pair_lost'](*x); global SIZE; SIZE=x[3].size; seen.append((x[-1],ns['OWN']/2.22e-16,r[0],u[1])); return r
ec._pair_lost=spy
from collections import Counter
c=Counter(); worst=[]
import time; t0=time.time(); it=0
while time.time()-t0<55:
    rng=np.random.default_rng([seed0,it]); it+=1
    j=int(rng.choice([20,40,80])); h,a,b,r=balanced(j)
    L=rng.choice([0,1,30,1e3,1e5]); slope=rng.choice([1.,1.,1.,-1.,.5]); g=10**rng.uniform(-7,-3)
    s=L+.5*h; base=(L+(1+g)*(s-L)) if slope==1 else slope*s
    delta=10**rng.uniform(-16,-9)*rng.choice([1,max(L,1)])
    z=base+delta*b
    wt=np.where(h,1.,10**rng.choice([0,0,3,4]))
    y=.5+.15*(2*a-1)*b+r*np.where(h,rng.choice([.05,1e-6,0]),.05)
    m=int(rng.integers(0,4)); 
    if m: y[rng.choice(len(y),m)]+=10**rng.uniform(-16,-3)
    d=pd.DataFrame(dict(S=s,Z=z,W=b,A=a,Y=y,psu=np.arange(len(y))//16,wt=wt))
    kw=dict(cluster='psu',weights='wt',q_bounds=(0.,1.),treatment_learner=DummyClassifier(strategy='uniform'),outcome_learner=DummyRegressor(strategy='constant',constant=.5),cross_fit=True,n_folds=5,random_state=1)
    seen.clear(); o=read(d,scale,**kw)
    if not seen: c['full rank '+o[0][:12]]+=1; continue
    held,own,share,ratio=seen[-1]
    zone='own<=16eps' if own<=16 else 'own<1e6eps' if own<1e6 else 'own larger'
    c[zone+' '+o[0][:12]]+=1
    size=SIZE
    if o[0] in('supported','experimental'):
        old=pt.TARGETING_SPAN_RTOL; pt.TARGETING_SPAN_RTOL=1e-14; ref=read(d,scale,**kw); pt.TARGETING_SPAN_RTOL=old
        lin=read(d.assign(Z=base),scale,**kw)
        if ref[0] in('supported','experimental'):
            E=2.22e-16*size; worst.append((zone,abs(o[1]-ref[1])/E,abs(o[1]-lin[1])/E,o[2]/E,ref[2]/E,share,ratio,it-1,o[0],delta/max(L,1)/2.22e-16,L,g))
        else: c[zone+' no reference']+=1
print(scale,seed0,it,dict(c))
f='   |kept-direct| %.3g  |kept-linear copy| %.3g  SE %.3g  direct SE %.3g | share %.1e ratio %.1e draw %d %s delta %.0f ulp L %g g %.0e'
print('all in roundings of the largest curve value')
for zone in ('own<=16eps','own<1e6eps','own larger'):
    w=[x for x in worst if x[0]==zone]
    print(zone,len(w))
    for x in sorted(w,key=lambda x:-x[1])[:4]: print(f%x[1:])
    if zone!='own<=16eps':
        print('  by error over direct SE')
        for x in sorted(w,key=lambda x:-x[1]/x[4])[:5]: print(f%x[1:])
