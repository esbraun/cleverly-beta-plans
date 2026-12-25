# decision gate and controls on the plan's silent laws; both thin targets
import sys,multiprocessing as mp; from rv import *; import laws
C={'silent0':dict(K=12,rare=0,base=.05,scale=.2),'silent1':dict(K=12,rare=1,base=.05,scale=.2),'silent40':dict(K=40,rare=1,base=.02,scale=.1)}
def one(a):
    nm,r=a; rng=np.random.default_rng([71,r]); f,tr=laws.draw(rng,kind='bin',**C[nm])
    try: res=laws.fit(f,'bin',r)
    except Exception: return None
    o,F=analyze(res); o['const']=f.Y[(f.A1==1)&(f.A2==C[nm]['rare'])].nunique()==1; o['tr']=tr; return o
if __name__=='__main__':
    nm=sys.argv[1]
    with mp.Pool(2) as p: O=[x for x in p.map(one,[(nm,r) for r in range(int(sys.argv[2]))],chunksize=10) if x]
    for k in (('first','modifier') if nm=='silent0' else ('modifier','contrast')):
        v=laws.NAMES[k]; c=np.array([o['const'] for o in O]); sh=np.array([o[v]['share'] for o in O]); d=np.array([o[v]['d'] for o in O]); ev=np.array([o[v]["share2"] for o in O]); h=(sh>.10)|(ev<.5)|(d<2)
        cov=np.array([o[v]['today'][0]<=o['tr'][k]<=o[v]['today'][1] for o in O]); new=np.array([o[v]['new'][0]<=o['tr'][k]<=o[v]['new'][1] for o in O])
        print(nm,k,'fits',len(O),'constant',c.sum(),'withheld',h.sum(),'mismatches',(h!=c).sum(),"events constant max",ev[c].max().round(2),"varies min",ev[~c].min().round(2),'d<2:',(d<2).sum(),'min d',d.min().round(2),'today all',cov.mean().round(4),'shown new',new[~h].mean().round(4),flush=True)
