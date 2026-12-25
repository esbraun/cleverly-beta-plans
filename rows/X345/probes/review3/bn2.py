import sys,numpy as np,pandas as pd
sys.path.insert(0,'.')
from tests.studies import boundary_node_laws as L, boundary_node_ltmle as S, boundary_node_properties as P
from tests.studies.evidence.seeds import stream_seed
d=pd.read_parquet('./tests/canonical/boundary_node_ltmle/property-replicates.parquet')
d=d[d.cell.str.endswith('__supplemented')]
for c in S.CELLS:
    f=[]
    R=4000
    for r in range(R):
        fr=L.law_of(c.variant).draw(c.n,np.random.default_rng(stream_seed(S.STUDY,P.SAMPLE_STREAM,P.FAMILY,c.name,r)),cluster_size=c.cluster_size)
        row=[]
        for a in (1,0):
            mm=[]
            for t in range(1,5):
                if c.variant.startswith('held'):
                    ok=(fr.A==a)&(fr.time>=t); y=((fr.time==t)&(fr.event==1))[ok]; u=np.flatnonzero(ok)
                else:
                    ok=np.ones(len(fr),bool)
                    for s in range(1,t+1): ok&=(fr[f'A{s}']==a).to_numpy()
                    ok&=fr[f'Y{t}'].notna().to_numpy(); y=fr[f'Y{t}'][ok]; u=(fr['cluster'][ok] if c.cluster_size else np.flatnonzero(ok))
                m=len(np.unique(u))
                if len(y) and y.nunique()==1: mm.append((m,t))
            row.append(min(mm)[0] if mm else 99)
        f.append(row)
    f=np.array(f)
    for tgt,m in (('always',f[:,0]),('never',f[:,1]),('contrast',f.min(1))):
        q=d[d.cell==f'{c.name}__{tgt}__supplemented'].sort_values('replicate')
        q=q[q.replicate<R]; m=m[q.replicate]; fire=q.firing.to_numpy()==1; low=(m<=5)
        cov=q.covered.to_numpy()
        print(c.name,tgt,c.n,'gated',S.firing_gated(c,tgt),'firing',fire.sum(),'mine flagged',(m<99).sum(),'m<=5',low.sum(),'cov firing m<=5',cov[fire&low].mean().round(3) if (fire&low).any() else None,'firing cov now',cov[fire].mean().round(3) if fire.any() else None,'after floor',(cov*~low)[fire].mean().round(3) if fire.any() else None,'all now',cov.mean().round(4),'all after',(cov*~low).mean().round(4),flush=True)
