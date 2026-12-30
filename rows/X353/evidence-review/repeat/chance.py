import numpy as np,pandas as pd
from scipy.stats import binom,betabinom,norm
from tests.studies import thin_node_supplement as d,thin_node_supplement_properties as pr,thin_node_supplement_pilot as p,canonical_thin_node_supplement as c
t=pd.read_csv(p.TABLE)
pilot={d.seed_of(p.STREAM,k,i) for k in d.CELLS for i in range(2000)}
decl=[d.seed_of(s,k,i) for k,i,_,s in pr.payloads()+pr.payloads(10)]
decl.extend(c.replicate_seed(c.STUDY,'primary',i) for i in range(c.PRIMARY_REPLICATES))
print(len(pilot),len(decl),len(set(decl)),len(pilot.intersection(decl)))
x=d.CELLS['rare_zero']
z=[]
for i in range(2000):
    rng=np.random.default_rng(d.seed_of(p.STREAM,x.name,i))
    rng.binomial(1,.5,2000)
    if not rng.binomial(1,np.full(2000,.003)).any():z.append(i)
print('zero treated pilot',z)
q=.997**2000
print('loss gate',q,binom.sf(10,2000,q),binom.cdf(24,2400,q),betabinom.cdf(24,2400,11.5,1989.5),binom.cdf(24,2400,.0055))
rng=np.random.default_rng(94231)
N=100000
def pred(n,k,m):return rng.binomial(n,rng.beta(.5+k,.5+m-k,N))
probs={}
for name,cell in d.CELLS.items():
    if cell.role!='gated':continue
    a=t[t.cell==name].set_index('arm')
    r=a.loc['rule']
    n=cell.replicates
    l=pred(n,r.lost,2000)
    f=pred(n-l,r.flagged,2000-r.lost)
    h=pred(f,r.flagged_covered,r.flagged)
    ok={'loss':l<=.01*n,'coverage':h>binom.ppf(.995,f+l,.90)}
    for arm in set(cell.controls)|({'binomial'} if cell.gain else set()):
        b=a.loc[arm]
        g=pred(h,b.gained,r.flagged_covered)
        w=pred(f-h,b.forgone,r.flagged-r.flagged_covered)+l
        if arm in cell.controls:ok[arm]=h-g+w<binom.ppf(.005,f+l,.90)
        if arm=='binomial' and cell.gain:ok['gain']=binom.sf(g-1,g+w,.5)<.005
    if cell.gain:
        shown=r.shown*(n-l)/(2000-r.lost)
        inflation=(shown+l*r.se_largest)/(shown+l)*np.sqrt((shown+l-1)/(shown-1))
        sig=r.se_ratio_spread
        ok['width']=rng.normal(np.log(r.se_ratio*inflation),sig*np.sqrt(1/shown+1/r.shown))+norm.ppf(.995)*sig/np.sqrt(shown)<np.log(2)
    for k,v in ok.items():probs[name+' '+k]=v.mean()
    print(name,'joint',np.logical_and.reduce(list(ok.values())).mean())
print('weakest',sorted(probs.items(),key=lambda kv:kv[1])[:7])
a=t.query("cell=='primary' and arm=='rule'").iloc[0]
m=c.STUDY.margins
n=2400
l=pred(n,2000-a.shown,2000)
h=pred(n-l,a.covered,a.shown)
print(m,'primary loss & coverage',((l<=24)&(h>binom.ppf(.995,n,m.coverage_floor))).mean())
from tests.unit.test_thin_node_supplement_design import test_the_committed_pilot_gives_every_gate_room as test
test()
print('pilot test passed')
orig=p._drawn
p._drawn=lambda rng,hits,trials,draws,studies:np.zeros(studies,dtype=int) if trials==2000 and hits<=11 else orig(rng,hits,trials,draws,studies)
test()
print('pilot test also passes ignoring losses')
