"""Compare reference rules on the corrected curve."""
import os; os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
import sys,json,warnings,time,zlib,dataclasses,numpy as np, multiprocessing as mp
import proto2 as P,laws,proto
from cleverly.exceptions import CleverlyError
from cleverly.inference.influence import influence_variance
if __name__=="__main__": cells=json.load(open(sys.argv[1])); R=int(sys.argv[2])
KEYS=('first','modifier','contrast')
def one(a):
    name,kw,r=a; warnings.simplefilter('ignore'); rng=np.random.default_rng([3274,zlib.crc32(name.encode()),r])
    f,tr=laws.draw(rng,**kw)
    try: res=laws.fit(f,kw['kind'],r)
    except CleverlyError: return name,None,None
    st,sol,data=P.CAP['stage'],P.CAP['sol'],P.CAP['data']; n=data.n; T=P.rowroot(st,sol); mu=P.S._reference_curve(st,sol.psi,sol.weights,T)[1]
    lev={g.label:P.S._level_curve(sol,P.S._regimen_inputs(data,P.CAP['nodes'],g.codes),T,mu) for g in P.CAP['regimens']}
    load={f'ey_regimen[{k}]':v[2] for k,v in lev.items()}
    blips=[k for k in res.estimates if k.startswith('blip[')]
    des=P.S._reference_design(st,sol,np.arange(n),{b:i for i,b in enumerate(blips)},load,{'ate_regimen[a vs n]':('ey_regimen[a]','ey_regimen[n]')})
    out={}
    for k in KEYS:
        v=laws.NAMES[k]; e=res[v]; c=T[:,blips.index(v)] if v in blips else lev['a'][1]-lev['n'][1]
        d=des.deciding_df({v:1.0}); base=dataclasses.replace(e,influence_curve=c,variance=float(influence_variance(c,None)))
        cap=lambda x,z: z if round(d+1)>=40 else dataclasses.replace(z,deciding_df=x)
        out[k]=dict(psi=e.psi,se0=e.std_error,se=base.std_error,d=d,today=e.ci,root=base.ci,rootmin=cap(d,base).ci,todaymin=cap(d,e).ci,root5=cap(max(d,5.),base).ci)
    return name,out,tr
if __name__=='__main__':
    t=time.time(); got={}
    with mp.Pool(int(sys.argv[3])) as p:
        for name,o,tr in p.imap_unordered(one,[(n,kw,r) for n,kw in cells.items() for r in range(R)],chunksize=25):
            if o: got.setdefault(name,[]).append((o,tr))
    print('sec',round(time.time()-t))
    for name in cells:
        g=got[name]; print(name,'kept',len(g))
        for k in KEYS:
            tr=g[0][1][k]; A=[o[k] for o,_ in g]; sd=np.std([a['psi'] for a in A],ddof=1); d=np.median([a['d'] for a in A])
            if d>=39: continue
            print(f"  {k:9} d {d:5.1f} SEr {np.sqrt(np.mean([a['se0']**2 for a in A]))/sd:.3f}->{np.sqrt(np.mean([a['se']**2 for a in A]))/sd:.3f} |",' '.join(f"{v} {np.mean([a[v][0]<=tr<=a[v][1] for a in A]):.3f}/{np.median([a[v][1]-a[v][0] for a in A]):.2f}" for v in ('today','todaymin','root','rootmin','root5')))
