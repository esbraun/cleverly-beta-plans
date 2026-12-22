import json,numpy as np
from scipy.stats import beta,binom
KEYS=['A1','A2int','A2xA1','contrast']
def load(f):
    return [x for x in json.load(open('/tmp/x231/'+f)) if 'e' in x]
def cp(h,n,a=.01): return beta.ppf(a/2,h,n-h+1),beta.ppf(1-a/2,h+1,n-h)
R=30000
hs=np.arange(R+1); lo=beta.ppf(.005,hs,R-hs+1); hi=beta.ppf(.995,hs+1,R-hs)
def band(L,U): 
    ok=np.flatnonzero((lo>=L)&(hi<=U)); return ok.min(),ok.max()
b=band(.94,.97); d=band(.935,.965)
print('hit band rare',b,b[0]/R,b[1]/R,'dense',d[0]/R,d[1]/R)
pas=lambda p,b=b: binom.cdf(b[1],R,p)-binom.cdf(b[0]-1,R,p)
for p in (.932,.9345,.9375,.941,.943,.944,.945,.946,.947,.948,.95): print('true',p,'pass',round(pas(p),5))
rng=np.random.default_rng(1)
joint=1
for cell,files,tg in (('rare0',[('rare10.json','hc2'),('p2_rare10.json','hc2')],[0,2]),('rare1',[('rare11.json','hc2'),('p2_rare11.json','hc2')],[2,3]),('r04b',[('p2_r04b.json','hc2')],[0,2]),('dense',[('p2_dense.json','hc2')],[0,1,2,3])):
    rows=[];pl=[];K=[]
    for f,v in files:
        ok=load(f); rows+= [[r[:6] for r in x['e'][v]] for x in ok]; pl+=[[r[:5] for r in x['e']['plain']] for x in ok]; K+=[x['k'] for x in ok]
    a=np.array([[r[:5] for r in x] for x in rows]);p=np.array(pl);K=np.array(K)
    for q in tg:
        n=len(a);h=int(a[:,q,2].sum());hp=int(p[:,q,2].sum());sd=a[:,q,0].std()
        # predictive pass
        ps=rng.beta(h+.5,n-h+.5,20000); bb=d if cell=='dense' else b
        pr=pas(ps,bb).mean()
        print(cell,KEYS[q],'n',n,'corr',round(h/n,4),'99CI',np.round(cp(h,n),4),'pass@hat',round(pas(h/n,bb),3),'predictive',round(pr,3),'| plain',round(hp/n,4),'rms',round(np.sqrt((a[:,q,1]**2).mean())/sd,3),round(np.sqrt((p[:,q,1]**2).mean())/sd,3),'K6 share',round((K==6).mean(),3))
    if cell!='dense':
        # bootstrap whole-fit joint predictive
        J=[]
        for _ in range(3000):
            i=rng.integers(0,n,n); c=a[i][:,tg,2].mean(0); J.append(np.prod([pas(x) for x in c]))
        print('  cell joint predictive (indep. given truth)',np.mean(J)); joint*=np.mean(J)
print('joint rare cells',joint)
