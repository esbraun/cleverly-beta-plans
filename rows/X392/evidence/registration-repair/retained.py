"""Check the six retained digests independently against the preregistration snapshot."""
import hashlib,json,warnings
from pathlib import Path
import pandas as pd
import numpy as np
import pyarrow.parquet as pq
warnings.simplefilter('ignore',pd.errors.Pandas4Warning)
m=json.loads(Path('tmle/tests/canonical/few_cluster_point_estimands/manifest.json').read_bytes())
for name,expected in m['composite']['retained_sha256'].items():
    file=Path('before')/name
    parquet=file.suffix=='.parquet'
    opts=dict(keep_default_na=False,na_values=[''],float_precision='round_trip')
    fields=pq.ParquetFile(file).schema.names if parquet else pd.read_csv(file,nrows=0,**opts).columns
    label=next(k for k in ['option','scenarios','estimate_cell','cell'] if k in fields)
    def column(k):
        if parquet:
            return pd.read_parquet(file,columns=[k],use_threads=False)[k]
        return pd.read_csv(file,usecols=[k],**opts)[k]
    keep=~column(label).str.contains('projection_log_ratio',regex=False)
    sha=hashlib.sha256()
    for k in sorted(fields):
        v=column(k)[keep]
        sha.update(f'{k}:{len(v)}:'.encode())
        if k!='seed' and pd.api.types.is_numeric_dtype(v):
            vals=v.to_numpy(dtype='<f8',na_value=np.nan)
            vals=np.where(np.isnan(vals),np.nan,vals)
            sha.update(vals.tobytes())
        else:
            for i in range(0,len(v),100000):
                sha.update('\x1f'.join('' if pd.isna(t) else str(t) for t in v.iloc[i:i+100000]).encode())
    print(name,keep.sum(),sha.hexdigest(),sha.hexdigest()==expected,flush=True)
    assert sha.hexdigest()==expected
