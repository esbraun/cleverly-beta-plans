"""Coverage of the ratio intervals of X352 on draws that the constant-level rule flags.\nusage: coverage.py DRAWS covered CELL [CELL ...], from a cleverly-tmle checkout with both rows."""
import warnings,sys; warnings.simplefilter('ignore')
import tests.studies.policy_ratio_interval as S, pandas as pd, numpy as np
c=pd.read_parquet('tests/canonical/policy_ratio_interval/rows.parquet')
if sys.argv[1]=='cols': print(c.columns.tolist()); print(c.groupby(['cell','read'])[['lost','covered']].mean() if 'covered' in c else c.head()); sys.exit()
N=int(sys.argv[1]); col=sys.argv[2]
for cell in sys.argv[3:]:
    L=[]
    for i in range(N):
        for r in S.run_key(cell,i,smoke=False): L.append((i,r['read'],r['lost']))
    L=pd.DataFrame(L,columns=['index','read','hit'])
    m=c[(c.cell==cell)].merge(L,on=['index','read'])
    for (rd,h),g in m.groupby(['read','hit']): print(cell,rd,'hit' if h else 'no',len(g),'covered',int(g[col].sum()),round(g[col].mean(),3),'lost before',int(g.lost.sum()),flush=True)
