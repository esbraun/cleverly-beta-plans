import sys,numpy as np,pandas as pd
sys.path.insert(0,'.')
from tests.studies import boundary_node_laws as L, boundary_node_ltmle as S, boundary_node_properties as P
from tests.studies.evidence.seeds import stream_seed
d=pd.read_parquet('./tests/canonical/boundary_node_ltmle/property-replicates.parquet')
def go(name,reg,R):
    c=S.CELL_BY_NAME[name]; q=d[d.cell==f'{name}__{reg}__supplemented'].sort_values('replicate').set_index('replicate'); a={'always':1,'never':0}[reg]
    agree=0; ms=[];cv=[]
    print(name,'rows',len(q))
    for r in range(R):
        if r not in q.index: continue
        fr=L.law_of(c.variant).draw(c.n,np.random.default_rng(stream_seed(S.STUDY,P.SAMPLE_STREAM,P.FAMILY,name,r)),cluster_size=c.cluster_size)
        if c.variant.startswith('held'): ok=(fr.A==a)&(fr.time>=4); y=((fr.time==4)&(fr.event==1))[ok]
        else:
            ok=fr.Y4.notna()
            for s in range(1,5): ok&=fr[f'A{s}']==a
            y=fr.Y4[ok]
        fl=len(y)>0 and y.nunique()==1; agree+=int(fl==(q.firing[r]==1))
        if fl: ms.append(len(y)); cv.append(q.covered[r])
    ms=np.array(ms);cv=np.array(cv); print(name,reg,'draws',R,'node 4 flag agrees',agree,'flagged',len(ms),{int(k):(int((ms==k).sum()),round(float(cv[ms==k].mean()),3)) for k in range(1,7) if (ms==k).any()},'m<=5',(ms<=5).sum(),cv[ms<=5].sum(),'median m',np.median(ms))
go('interior_n100','always',4000); go('held_n200','always',1500); go('held_zero_n200','always',1500)
