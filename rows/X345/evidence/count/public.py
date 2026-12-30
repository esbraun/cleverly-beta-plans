"""Read the available public flags separately from stored endpoints."""
from pathlib import Path
import pandas as pd,pyarrow.parquet as pq
from tests.studies import canonical_adaptive_iptw_pairing as pair
D=Path(__file__).parent
rows=[]
for src in sorted((D/'freeze').glob('*.parquet')):
    k,p=src.stem.split('.')
    meta=pq.ParquetFile(src)
    fields=meta.schema.names
    group='scenario' if p=='P' else 'cell'
    cols=[c for c in [group,'role','property','withheld','raised','finite_limits','status','label','inference_status'] if c in fields]
    frame=meta.read(columns=cols,use_threads=False).to_pandas()
    for name,g in frame.groupby(group,sort=False):
        known='?';label='?';public='?';rule='stored only'
        if p=='P' and k.startswith('adaptive_tmle'):
            known='working_model_projection';label='experimental';public='shown';rule='atmle_result.py 826 and 1203'
        elif p=='P' and (k=='adaptive_iptw_regime_missing_crossfit' or (k=='adaptive_iptw_pairing' and name in pair.POINT_ONLY)):
            known='estimated_mechanism_plugin';public='withheld';rule='iptw.py 1154 and declared estimated mechanism'
        elif k=='adaptive_iptw' and p=='P':
            public='shown';rule='canonical_adaptive_iptw.py reads ci directly'
        elif 'withheld' in cols:
            public='row flag';rule='committed withheld, see freeze'
        rows.append([k,p,name,len(g),g.finite_limits.sum() if 'finite_limits' in cols else None,g.withheld.dropna().astype(str).str.lower().isin(['','false','0','0.0','none']).eq(False).sum() if 'withheld' in cols else None,known,label,public,rule,*['|'.join(sorted(set(map(str,g[col].unique())))) if col in cols else '' for col in ('property','role')]])
pd.DataFrame(rows,columns=['study','phase','key','rows','finite_limits','withheld','inference','label','public','source','property','role']).to_csv(D/'public.csv',index=False,lineterminator='\n')
print(len(rows),'stored groups')
