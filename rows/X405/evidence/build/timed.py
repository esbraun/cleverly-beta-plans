from time import process_time,perf_counter
from tests.studies import learned_rule_fold_covariance_properties as f,learned_rule_optimal_regret_properties as r
from tests.studies import few_cluster_arm_means_ltmle as few
for m,name in [(f,"no_effect_5_folds"),(r,"covariates_20_5_folds")]:
    start,wall=process_time(),perf_counter()
    key=(name,0,1,870991,870992)
    rows=m._fit([key],1)
    assert len(rows)==len(m.cells_of(name)) and m._validate(rows) is None
    print(name,len(rows),round(process_time()-start,3),round(perf_counter()-wall,3))
for law in few.SIZE_LAWS:
    start,wall=process_time(),perf_counter()
    rows=few.fit_rows(law,4,0,few.draw(law,4,870993),budget=1)
    assert len(rows)==15
    print(law,len(rows),round(process_time()-start,3),round(perf_counter()-wall,3))
