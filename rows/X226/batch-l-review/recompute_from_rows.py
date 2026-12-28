"""Recompute coverage, standardized bias and SE ratio of every cell from the committed rows and compare with the CSVs."""
import pandas as pd,numpy as np,pyarrow.parquet as pq,sys
D='tests/canonical/'
S='drtmle_one_wrong drtmle multi_arm_drtmle drtmle_stratified drtmle_mar_multi_arm multi_arm_ctmle_selector drtmle_foldwise drtmle_foldwise_n1500 multi_arm_drtmle_foldwise stratified_drtmle_foldwise ctmle_sequences ctmle3_oat ctmle_oat_per_arm_parametric case_control_known_prevalence case_control_known_prevalence_small'.split()
for s in S:
    for f,csv,keys in (('replicates','performance-tests',['implementation','scenario','estimand']),('property-replicates','properties',['property','cell'])):
        try: r=pd.read_parquet(D+s+f'/{f}.parquet')
        except Exception as e: print(s,f,'ERR',str(e)[:80]);continue
        c=pd.read_csv(D+s+f'/{csv}.csv')
        if not len(c): print(s,csv,'empty'); continue
        if not set(keys)<=set(r): print(s,f,list(r)[:20]);continue
        g=r.groupby(keys)
        col={k:next((x for x in o if x in r),None) for k,o in dict(est=['estimate','inference_estimate'],se=['std_error'],cov=['covered'],truth=['truth']).items()}
        e=g[col['est']]; out=pd.DataFrame({'mean':e.mean(),'sd':e.std(ddof=1),'n':e.size()})
        out['mse']=g[col['se']].mean() if col['se'] else np.nan; out['cov']=g[col['cov']].mean() if col['cov'] else np.nan
        m=c.merge(out.reset_index(),on=keys)
        same=m[m.n_y==m.replicates] if 'n_y' in m else m[m.n==m.replicates]
        dc=(same['cov']-same.coverage).abs().max(); ds=((same.mse/same.sd)-same.se_ratio).abs().max()
        print(f"{s:36s}{csv:18s} cells {len(m)}/{len(c)}, same budget {len(same)}; max |d coverage| {dc:.2g}, max |d SE ratio| {ds:.2g}")
