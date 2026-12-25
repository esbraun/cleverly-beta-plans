"""The weighted binary laws of plan section 2.6 under the two-part rule."""
import sys,multiprocessing as mp,time; from rv import *; import laws
C={'wbin1_K20 risk .3-.65':dict(K=20,rare=1,wsd=1.),'wbin0_K20':dict(K=20,rare=0,wsd=1.),'wbin1_K30':dict(K=30,rare=1,wsd=1.),'wbin0_K30':dict(K=30,rare=0,wsd=1.),'wlow_K20 risk .1-.2':dict(K=20,rare=1,base=.1,scale=.3,wsd=1.)}
def one(a):
    nm,r=a; rng=np.random.default_rng([73,list(C).index(nm),r]); f,tr=laws.draw(rng,kind='bin',**C[nm])
    try: res=laws.fit(f,'bin',r)
    except Exception: return None
    o,F=analyze(res); y=f.Y[(f.A1==1)&(f.A2==C[nm]['rare'])]; o['m']=min(y.sum(),len(y)-y.sum()); o['tr']=tr; return o
if __name__=='__main__':
    with mp.Pool(4) as p:
        for nm in C:
            O=[x for x in p.map(one,[(nm,r) for r in range(int(sys.argv[1]))],chunksize=10) if x]
            for k in (('first','modifier') if C[nm]['rare']==0 else ('modifier','contrast')):
                v=laws.NAMES[k]; e=np.array([o[v]['share2'] for o in O]); s=np.array([o[v]['share'] for o in O]); d=np.array([o[v]['d'] for o in O]); h=(e<.5)|(s>.1)|(d<2)
                c=lambda w:np.array([o[v][w][0]<=o['tr'][k]<=o[v][w][1] for o in O]); t,n=c('today'),c('new'); m=np.array([o['m'] for o in O])
                print(nm,k,'fits',len(O),'withheld',h.mean().round(3),'today all',t.mean().round(3),'today withheld',t[h].mean().round(3),'new all',n.mean().round(3),'new shown',n[~h].mean().round(3),'median rarer-value rows on withheld',np.median(m[h]),flush=True)
