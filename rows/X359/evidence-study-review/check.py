from pathlib import Path
import pandas as pd, numpy as np
s=Path('scratch')
d=Path('tmle/tests/studies')
for f in ['before','after']:
    lines=(s/(f+'.csv')).read_bytes().splitlines(keepends=True)
    hist=[x for x in lines if b'history' in x]
    print(f,len(lines),len(hist),lines[-1])
    if f=='before': old=hist
    else: print('history identical',old==hist)
a=pd.read_parquet(s/'before.parquet')
b=pd.read_parquet(d/'projection_methods_probes.parquet')
for df in (a,b): print(df.groupby(['version','mode']).replicate.nunique())
print('history',a.query("version=='history'").equals(b.query("version=='history'")))
print(b.groupby('version').commit.unique())
from tests.unit import test_projection_methods_design as t
t.test_a_draw_with_a_withheld_interval_keeps_every_row()
g=t.study.GROUP_BY_LABEL[t.study.THREE]
frame,truth=t.study.draw_from_seed(g.label,g.n,t.properties.sample_seed(g.label,1766,'pilot'))
fit=t.study.fit_group(g,frame,random_state=t.properties.fold_seed(g.label,1766,'pilot'))
print([(k,v.inference) for k,v in fit['estimates'].items()])
print(pd.DataFrame(t.properties._rows(g,1766,truth,fit)).to_string(index=False))
for mode in t.limit.probe_modes():
    t.test_a_probe_replicate_refits_to_its_committed_row(mode)
    print(mode,'ok')
