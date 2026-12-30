import pandas as pd,glob,pyarrow.parquet as pq,numpy as np
R='/home/user/x337-head/tests/canonical/few_cluster_longitudinal_designs/'
b=pd.read_parquet('/tmp/x337p/fc/base.parquet'); print(b.columns.tolist(),len(b),b.cell.nunique())
b=b[b.cell.str.endswith('__t_reference')]; b['estimate_cell']=b.cell.str.removesuffix('__t_reference')
want=set(b.estimate_cell)
A=[]
for f in sorted(glob.glob(R+'property-audit-rows*')):
    for x in pq.ParquetFile(f).iter_batches(columns=['estimate_cell','replicate','estimate','std_error'],batch_size=500000):
        x=x.to_pandas(); x=x[x.replicate<10]; x['estimate_cell']=x.estimate_cell.astype(str); A.append(x[x.estimate_cell.isin(want)])
A=pd.concat(A); print(len(A)); m=b.merge(A,on=['estimate_cell','replicate'],suffixes=('','_c'))
print(len(b),len(m),((m.estimate-m.estimate_c).abs()>1e-12).sum(),((m.std_error-m.std_error_c).abs()>1e-12).sum(), (m.estimate-m.estimate_c).abs().max())
