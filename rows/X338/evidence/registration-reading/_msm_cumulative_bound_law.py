"""Direct integrations of the plan, plus Mix treatment counts from data seeds only."""
from msm_cumulative_bound import *
from scipy.special import roots_hermitenorm, expit
from itertools import product
from scipy.stats import beta
def truth(nodes):
    w=np.arange(-1.,2.)
    z,q=roots_hermitenorm(nodes)
    q=q/q.sum()
    def F(w,s,a,b):
        p=expit(-.2+.6*w+.8*a)
        v=-.5+.7*w+.4*a+.5*b+.3*s
        return (1-p)*expit(v)+p*expit(v+.6)
    def marginal(a,b):
        return (.8*F(w,0,a,b)+.2*F(w,1,a,b)).mean()
    def blip(w,weights,smooth):
        out=np.zeros(2)
        for a,l in product([0,1],repeat=2):
            p=expit(-.2+.6*w+.8*a)
            mass=.5*weights*(p if l else 1-p)
            base=-.5+.4*a+.6*l
            for b in [0,1]:
                eta=base+.5*b+(.7*w+.8*b*w+.8*(b-.5)*w**2 if smooth else .5*w+.6*b*w)
                out[b]+=(mass*expit(eta)*w).sum()/(weights*w**2).sum()
        return out
    hh=blip(w,np.ones(3)/3,False)
    qb=blip(z,q,True)
    print('Q reference, active, difference',*qb,qb[1]-qb[0])
    def G(a):
        v=z[:,None]
        p=expit(-.2+.6*z+.8*a)
        score=-.5+.5*z+.9*a+.3*v
        return q@(v*((1-p)*expit(score)+p*expit(score+.6)))@q
    out={}
    for keys,val in [
        ('C1 C2 C3',F(w,1,0,0).mean()),('C4',marginal(0,0)),
        ('S4',marginal(0,1)),('C5 E1',(marginal(1,1)-marginal(0,0))/2),
        ('C6 C7 N2',hh[1]-hh[0]),('C8 I8',qb[1]-qb[0]),
        ('C9',G(1)-G(0)),('S1 S2 S3',(F(w,0,1,1)-F(w,0,0,0)).mean()),
        ('N1',(F(w,1,1,1)-F(w,1,0,0)).mean()),('O Rare',q@(F(z,0,1,1)-F(z,0,0,0))),
        ('E2',sum((expit(-.2+.6*w+.8*a) if l else expit(.2-.6*w-.8*a))*
                   expit(-.5+.5*w+.4*a+.5*b+.6*l+.6*b*w)*(b-.5)
                   for a,l,b in product([0,1],repeat=3)).mean()),('Mix',.012*2)]:
        out.update(dict.fromkeys(keys.split(),val))
    return out
for nodes in (80,160):
    target=truth(nodes)
    for a in csv('properties').itertuples():
        assert abs(target[a.cell.split('__')[0]]-a.truth)<1e-8
    print('all truths',nodes)
c=streams['Mix']
n=c['n']
sprob=np.array([.987,.001,.012])
aprob=np.array([.6,.396,.2])
print('expected group sizes, followers',n*sprob,n*sprob*aprob)
for k,f in batches(['cell','replicate','record_clipped','record_shown','record_ratio','covered']):
    if k!='Mix': continue
    b=f.iloc[::2].sort_values('replicate').reset_index(drop=True)
    o=f.iloc[1::2].sort_values('replicate').reset_index(drop=True)
    totals=np.empty((len(b),3),int)
    treated=np.empty_like(totals)
    for i in range(len(b)):
        rng=np.random.default_rng([conf['seed_root'],2,list(streams).index(k)+1,i,1])
        s=rng.choice(3,n,p=sprob)
        a=rng.random(n)<aprob[s]
        totals[i]=np.bincount(s,minlength=3)
        treated[i]=np.bincount(s[a],minlength=3)
    # Empirical treatment frequencies, as declared. Count separately by plan.
    frac=treated/np.maximum(totals,1)
    clip=treated*(frac<.4)
    other=(totals-treated)*((1-frac)<.4)
    print('observed group, treated, clipped treated',totals.mean(0),treated.mean(0),clip.mean(0))
    print('clipped controls by group',other.mean(0))
    assert (b.record_clipped==(clip+other).sum(1)).all()
    print('record comparison',(b.record_clipped==(clip+other).sum(1)).mean())
    for label,sel in [('all',b.record_shown>=0),('shown',b.record_shown==1),
                      ('low ratio shown',(b.record_shown==1)&(b.record_ratio<.95))]:
        count=clip.sum(1)
        print(label,'median clipped treated',np.median(count[sel]))
        for sub in (count<=12,count>12):
            hits=b.covered[sel&sub]
            print(len(hits),hits.sum(),hits.mean(),o.covered[sel&sub].sum(),
                  beta.ppf(.005,hits.sum(),len(hits)-hits.sum()+1),
                  beta.ppf(.995,hits.sum()+1,len(hits)-hits.sum()))
