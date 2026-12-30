"""One or two ladder fits taken out of the committed study: the registered summary and its loss accounting."""
import pandas as pd,numpy as np,time,sys
from tests.studies import hazard_time_varying_multinode_properties as hp
from tests.studies.evidence import property_failures as pf
c=pd.read_parquet('tests/canonical/hazard_time_varying_multinode/property-replicates.parquet')
s=pd.read_csv('tests/canonical/hazard_time_varying_multinode/properties.csv')
fam='root_n_and_efficiency'; c=c[c.property==fam]
for size,lost in ((8000,[482]),(8000,[482,7])):
    cells=[f'multinode_contrast__n_{size}',f'multinode_policy__n_{size}']
    d=c[~(c.cell.isin(cells)&c.replicate.isin(lost))].copy()
    rec=pd.DataFrame([dict(implementation='cleverly',group_id=f'properties/{fam}/n_{size}/r{i:09d}',scenarios=';'.join(f'{fam}/{x}' for x in cells),replicates=str(i),attempt=1,**{'class':'fit_error'},stage='fit',call='',message='x',seed='NA') for i in lost])
    d=pf.stamp(d,rec) 
    t=time.time(); su=hp.summarize_properties(d); print(len(su),'summary',time.time()-t); print(su[['cell','role','slope','slope_ci_lower','slope_ci_upper','passed','property_passed']].to_string())
    r=list(hp.STUDY.__dict__) and None
    w=[]
    for size2 in (size,):
        for i in range(800):
            for x in cells: w.append(dict(property=fam,cell=x,replicate=i,statistic='sample',value=float(np.random.default_rng(i).normal())))
    W=pd.DataFrame(w)[list(pd.read_parquet('tests/canonical/hazard_time_varying_multinode/property-failure-witnesses.parquet').columns)]
    a=pf.property_accounting(d,rec,su,record=hp.STUDY,module=hp,witnesses=W)
    print(a.groupby(['cell','leg'])[['leg_passed','gate_passed']].all()); print(a[a.leg.str.contains('slope|rate')][['cell','leg','complete_case','worst_case','leg_passed']].to_string())
