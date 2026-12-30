"""Do the committed draws and fits of few-cluster-longitudinal-designs come out equal? argv: label"""
import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd,pyarrow.parquet as pq,glob,sklearn
from tests.studies import few_cluster_longitudinal_designs as D, clustered_panel_laws as law
R="tests/canonical/few_cluster_longitudinal_designs/"
N=10; keys=[("k2_l3_none_competing","equal40",7),("k2_l2_none_survival","equal40",8),("k1_l2_none_end","equal40",6),("k2_l2_censored_end","unequal40",6)]
want=[f"{fit}-{d}-" for fit in ("ltmle_cross_fitted_known","ltmle_in_sample_known","ltmle_in_sample_estimated","ltmle_cross_fitted_estimated") for d,_,_ in keys]
A=[]
for f in sorted(glob.glob(R+"property-audit-rows*")):
    for b in pq.ParquetFile(f).iter_batches(columns=["estimate_cell","replicate","n","estimate","std_error","follow_share","dropped"],batch_size=200000):
        b=b.to_pandas(); c=b.estimate_cell.astype(str); A.append(b[(b.replicate<N)&c.str.startswith(tuple(want))])
A=pd.concat(A); A["estimate_cell"]=A.estimate_cell.astype(str)
print(sys.argv[1],"numpy",np.__version__,"sklearn",sklearn.__version__)
for d,sz,j in keys:
    for fit in ("ltmle_cross_fitted_known","ltmle_in_sample_known") if d[1]=="2" else ("ltmle_in_sample_known","ltmle_in_sample_estimated","ltmle_cross_fitted_known","ltmle_cross_fitted_estimated"):
        rows=[]
        for r in range(N):
            fr=law.draw(law.DESIGNS_BY_NAME[d],j,sz,D.draw_seed(d,sz,j,r,"property"))
            try: rows+=D.fit_rows(fit,law.DESIGNS_BY_NAME[d],sz,j,r,fr,requested=N)[0]
            except Exception as e: rows+=[]
        x=pd.DataFrame(rows); x=x[x.cell.str.endswith("__t_reference")]; x["estimate_cell"]=x.cell.str.removesuffix("__t_reference"); m=A.merge(x[["estimate_cell","replicate","n","estimate","std_error","follow_share"]],on=["estimate_cell","replicate"],suffixes=("","_y"))
        if not len(m): print(d,fit,"no match",x.estimate_cell.iloc[0],A.estimate_cell.iloc[0]); continue
        de=(m.estimate-m.estimate_y).abs(); ds=(m.std_error-m.std_error_y).abs()
        print(d,fit,"rows",len(m),"n equal",(m.n==m.n_y).all(),"follow diff",(m.follow_share-m.follow_share_y).abs().max(),"| est >1e-12",(de>1e-12).sum(),">1e-6",(de>1e-6).sum(),"max",f"{de.max():.2g}","| se >1e-6",(ds>1e-6).sum(),"max",f"{ds.max():.2g}",flush=True)
