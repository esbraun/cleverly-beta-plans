from pathlib import Path
import pandas as pd
f=Path('plans/rows/X353/probes/floors')
t=pd.read_csv('scratch/read/union/gates.csv')
want=sorted(f'{r.fit}-{r.design}-{r.estimand}__{r.sizes}__j{r.clusters}' for r in t.itertuples() if r.gated and not r.deferred)
actual=pd.read_csv('scratch/all.csv',index_col=0).loc[want]
cols=['look','decision','lost']+[k+'_pass_bound' for k in ('G1','G2-','G2+','C1','C2','lost')]
actual[cols].round(5).to_csv('scratch/cells.csv',float_format='%.4f',lineterminator='\n')
for name,ref in [('cells.csv','six-cells.csv'),('read.out','six-floors.out')]:
 assert Path('scratch',name).read_bytes()==(f/ref).read_bytes()
 print(ref,'byte identical')
