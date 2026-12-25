"""Projected study cells: run3's readings on the laws the study declares. Run with PYTHONPATH=the cleverly-tmle checkout."""
import sys, zlib, numpy as np, laws, run3, proto2 as P
from tests.studies import snmm_near_floor as nf
_draw=laws.draw
def draw(rng,law=None,**kw):
    if law is None: return _draw(rng,**kw)
    f=nf._r04b(rng) if law=='r04b' else nf._in_class(rng,0 if law=='rare0' else 1)
    return f,dict(first=2.,second=.5,modifier=.7,contrast=3.2)
laws.draw=draw
_fit=laws.fit
CELLS={'rare0':(dict(law='rare0',kind='gau'),3000),'rare1':(dict(law='rare1',kind='gau'),5000),'r04b':(dict(law='r04b',kind='gau'),3000),
 'bin0_K30':(dict(K=30,rare=0,kind='bin'),6000),'bin1_K30':(dict(K=30,rare=1,kind='bin'),6000),'wbin05_K50':(dict(K=50,rare=0,kind='bin',wsd=.5),6000),'wgau10_K12':(dict(K=12,rare=0,kind='gau',wsd=1.),3000)}
def main():
    import multiprocessing as mp,time
    run3.cells=CELLS; t=time.time()
    for name,(kw,R) in CELLS.items():
        with mp.Pool(4) as p: g=[(o,tr) for _,o,tr in p.imap_unordered(run3.one,[(name,kw,r) for r in range(R)],chunksize=25) if o]
        print(name,'attempts',R,'kept',len(g),'sec',round(time.time()-t),flush=True)
        for k in run3.KEYS:
            tr=g[0][1][k]; A=[o[k] for o,_ in g]; sd=np.std([a['psi'] for a in A],ddof=1); d=np.array([a['d'] for a in A])
            print(f"  {k:9} d {np.median(d):5.1f} share below 24 {np.mean(d<24):.2f} SEr {np.sqrt(np.mean([a['se0']**2 for a in A]))/sd:.3f}->{np.sqrt(np.mean([a['se']**2 for a in A]))/sd:.3f} |",' '.join(f"{v} {np.mean([a[v][0]<=tr<=a[v][1] for a in A]):.4f}" for v in ('today','rootmin')),flush=True)
main()
