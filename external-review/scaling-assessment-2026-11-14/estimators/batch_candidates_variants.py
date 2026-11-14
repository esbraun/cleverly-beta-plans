import json, time
from run_bounded import run, ROOT
cases=[(case,1000,30) for case in ['point_ctmle_ordered','point_ctmle_discrete','point_ctmle_lasso','point_ctmle_learners','point_ctmle_derivative','point_ctmle_oat','point_iptw_onestep','ep_cv','atmle_pooled']]
cases += [('atmle',100000,120),('plot_conditional',100000,90),('candidate_hist_gradient_boosting',100000,60),('candidate_random_forest',100000,60),('candidate_lasso',100000,60)]
started=time.perf_counter()
for case,n,seconds in cases:
    remaining=240-(time.perf_counter()-started)
    if remaining<15:
        print(json.dumps({'batch_paused_before':case,'n':n}),flush=True);break
    result=run(case,n,min(seconds,remaining),extra=('--profile',) if case in ('atmle','plot_conditional') else ())
    with (ROOT/'results.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
    print(json.dumps(result),flush=True)
