import numpy as np,pyarrow.parquet as pq,csv
from scipy.stats import t
root='tmle/tests/'
key='drtmle_known-projection_difference-cate_projection[(intercept)]__equal10__j20'
f=pq.ParquetFile(root+'canonical/few_cluster_point_estimands/property-audit-rows.parquet')
r=[]
for rows in f.iter_batches(8192,columns=['estimate_cell','estimate','truth','std_error','reference_df','replicate'],use_threads=False):
    i=np.flatnonzero(rows.column(0).to_numpy(False)==key)
    if len(i):r.append(np.column_stack([col.to_numpy(False)[i] for col in rows.columns[1:]]))
x,y,se,df,j=np.vstack(r).T
print(len(j),np.unique(j).size)
err=x-y; sd=err.std(ddof=1);w=t.ppf(.975,df)*se
print('record',sd,err.mean()/sd,(abs(err)<=w).mean())
I=np.argsort(j)
rng=np.random.default_rng(359)
samples=np.array([rng.choice(len(j),400,replace=True) for _ in range(1000)])
for b in [0,.10,.25,.30]:
    new=err+b*.10645441558228703
    loss=(abs(err)<=w).astype(int)-(abs(new)<=w)
    lower=.93889442858-np.maximum(0,loss[samples].mean(1))
    edge=abs(.0207092+b)+2.576/np.sqrt(8000)
    print('shift',b,'audit100 loss',loss[I].sum(),'coverage',np.mean(abs(new)<=w),'upper bias',edge,'screen pass',np.mean(lower>=.90),'with paired bias',np.mean((lower>=.90)&(edge<.25)))
with open(root+'canonical/few_cluster_point_estimands/properties.csv') as h:
    a=[abs(float(r['standardized_bias'])) for r in csv.DictReader(h) if r['cell'].startswith('drtmle_known-projection_difference') and r['cell'].endswith('__t_reference') and float(r['clusters'])>=20]
print(len(a),max(a),.25-max(a)-2.576/np.sqrt(8000))