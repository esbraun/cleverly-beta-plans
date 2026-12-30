"""Read committed RR rows and recover missing curve moments by study refit."""
from pathlib import Path
import sys,warnings,time
import pandas as pd
from tests.studies import canonical_tmle as ins, canonical_cvtmle as cv
warnings.filterwarnings("ignore")
module=ins if sys.argv[1]=="tmle3" else cv
s=module.STUDY
d=pd.read_parquet(s.artifacts/'replicates.parquet')
rows=d[(d.implementation==s.implementation)&(d.estimand=='rr')]
f=Path(__file__).with_name(sys.argv[1]+'.csv')
if not f.exists():
    f.write_bytes(b'i,shown,ratio,changed,point_gap,se_gap,old_endpoint_gap,cpu\n')
for row in rows.iloc[len(pd.read_csv(f)):].itertuples():
    start=time.process_time()
    D,_=module.draw_scenario(row.scenario,row.n,row.replicate)
    r=ins.fit_cleverly(D,row.scenario) if module==ins else cv.fit_cleverly(D)
    e=r.estimates['rr']
    score=2*abs(e.acceleration)/e.plugin_std_error
    assert e.reference_df is None and not e.curve_t_reference and r.data.cluster is None
    with f.open('a',newline='') as out:
        print(row.replicate,int(e.supplies_inference),score,int(e.supplies_inference and score>1),
              abs(e.psi-row.estimate),abs(e.plugin_std_error-row.std_error),
              max(abs(x-y) for x,y in zip(e.plugin_interval,[row.ci_lower,row.ci_upper])),
              time.process_time()-start,sep=',',file=out)
print(pd.read_csv(f).agg(['max','sum']))
