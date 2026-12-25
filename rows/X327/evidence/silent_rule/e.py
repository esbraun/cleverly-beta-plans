# silent_continuous: zero-inflated cost, risk of a cost .1, features A1 and L2, 12 rare treated rows
import multiprocessing as mp; from rv import *
def one(r):
    rng=np.random.default_rng([95,r]); n=2000; W=rng.normal(size=n); A1=rng.integers(0,2,n); L2=rng.normal(size=n); A2=rng.integers(0,2,n); i=np.flatnonzero(A1==1); A2[i]=0; t=rng.choice(i,12,replace=False); A2[t]=1
    y=np.where(rng.random(n)<.1,rng.exponential(size=n),0.); f=pd.DataFrame(dict(W=W,A1=A1,L2=L2,A2=A2,Y=y))
    try: res=fit(f,{1:[],2:['A1','L2']},'gau')
    except Exception as e: return str(e)[:150]
    o,F=analyze(res); o['const']=len(np.unique(y[t]))==1; return o
if __name__=='__main__':
    with mp.Pool(2) as p: O=p.map(one,range(800),chunksize=10)
    b=[o for o in O if isinstance(o,str)]; O=[o for o in O if not isinstance(o,str)]; print('refused',len(b),b[:1],'estimates',[k for k in O[0] if k!='const'])
    for k in [k for k in O[0] if k.startswith('blip')]:
        c=np.array([o['const'] for o in O]); s=np.array([o[k]['share'] for o in O]); d=np.array([o[k]['d'] for o in O]); ev=np.array([o[k]['share2'] for o in O]); h=(s>.10)|(ev<.5)|(d<2)
        print(k,'fits',len(O),'constant',c.sum(),'withheld',h.sum(),'mismatch',(h!=c).sum(),'events constant max',ev[c].max().round(2),'varies min',ev[~c].min().round(2))
        t=0.; new=np.array([o[k]['new'][0]<=t<=o[k]['new'][1] for o in O]); print('   shown coverage',new[~h].mean().round(3))
    k=[k for k in O[0] if 'A1' in k and k.startswith('blip[A2')][0]
    v=[o for o in O if not o['const']]; se=np.array([o[k]['se'] for o in v]); print('smallest shown SE over the median',(se/np.median(se)).min().round(4),'fits below .2 of it',np.mean(se<.2*np.median(se)).round(3))
