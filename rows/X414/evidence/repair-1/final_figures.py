from edit import styled
import figures as m
from read import *
from collections import defaultdict
other=defaultdict(list)
for ids,names in [([24,25,207,212],'drtmle_foldwise drtmle_foldwise_n1500'),([37,90],'few_cluster_adaptive_learners'),([70,239],'default_bands'),([182,184,197,198,202,350],'mtp_policy_variance'),([188],'outcome_floor_targeting'),([368],'stratified_drtmle_foldwise'),([379],'band_t_reference'),([391,396,397],'snmm_few_rows snmm_clustered_thin'),([383,384,386],'snmm_few_folds'),([394],'structural_nested_mean_repeated'),([349],'long_horizon_sdr')]:
 for i in ids:other[items[i][0]]+=names.split()
m.studies=lambda f:studies(f)+other[f]
m.p=styled
with (folder/'final-lookup.txt').open('w') as out:m.report(out)
