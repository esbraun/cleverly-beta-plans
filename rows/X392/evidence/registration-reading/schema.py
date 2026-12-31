from pathlib import Path
import pandas as pd, pyarrow.parquet as pq, json, hashlib
d=Path('tmle/tests/canonical/few_cluster_point_estimands')
b=Path('before')
def read(root,name,cols=None):
    return pd.read_csv(root/(name+'.csv'),usecols=cols,float_precision='round_trip')
if __name__=='__main__':
    x,y=[json.loads((z/'manifest.json').read_bytes()) for z in (b,d)]
    for k,v in y.items():
        print(k,len(str(v)),x.get(k)==v,str(v)[:190])
    print(x.keys()-y.keys())
    for f in d.glob('*.parquet'):
        t=pq.ParquetFile(f)
        print(f.name,t.metadata.num_rows,t.schema.names)
    print(read(d,'property-failures').groupby(['class','attempt']).size())
    print(read(d,'property-failure-accounting').groupby(['role','gate_passed','reason']).size())
    print(read(d,'properties',['property','role','passed','property_passed']).value_counts(dropna=False))
