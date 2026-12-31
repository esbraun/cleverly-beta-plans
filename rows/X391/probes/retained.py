"""Diagnostic only, one paired draw per replicate. Run from tmle."""
from studies import *
from tests.studies.evidence.performance import se_ratio_interval
from scipy.stats import binomtest
s=ss.STUDY
labels=[c for c in s.property_cells['interval_calibration'] if c.startswith(('weighted_','binary_weighted_')) and c.endswith(('all__declared','s0__declared'))]
data=pq.read_table(s.artifacts/'property-replicates.parquet',columns=['cell','replicate','n','estimate','std_error','covered'],filters=[('cell','in',labels)],use_threads=False).to_pandas()
start=time.process_time()
for i,c in enumerate(sorted(labels)):
    group=data[data.cell==c].sort_values('replicate')
    mask=np.array([screen('fold_evaluated_strata','interval_calibration',c,r.n,r.replicate)[0]>=35 for r in group.itertuples()])
    group=group[mask]
    pt=group.estimate.to_numpy()
    se=group.std_error.to_numpy()
    hit=int(group.covered.sum())
    ci=binomtest(hit,len(pt)).proportion_ci(.99)
    ratio=se_ratio_interval(pt,se,record=s,seed=int(np.random.SeedSequence([39127,2,i,1]).generate_state(1)[0]))
    print(c,len(pt),round(hit/len(pt),4),round(ci.low,4),round(se.mean()/pt.std(ddof=1),4),ratio,flush=True)
print('seconds',time.process_time()-start)
