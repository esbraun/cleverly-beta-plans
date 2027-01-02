import re,glob,pyarrow.parquet as pq,pandas as pd,sys
d=sys.argv[1]
for f in sorted(glob.glob(d+"/*")):
    if not f.endswith(("parquet","csv","csv.gz")): continue
    try:
        if f.endswith("parquet"):
            p=pq.ParquetFile(f); cols=p.schema_arrow.names; n=p.metadata.num_rows
        else:
            cols=list(pd.read_csv(f,nrows=2).columns); n=-1
    except Exception as e: print(f.split("/")[-1],e); continue
    print(f.split("/")[-1],n,cols[:14])
    c=next((x for x in ("cell","stem","cell_id","property","name") if x in cols),None)
    if c is None: continue
    s=pd.Series(dtype=str)
    s=(pq.read_table(f,columns=[c]).column(0).unique().to_pandas() if f.endswith("parquet") else pd.Series(pd.read_csv(f,usecols=[c])[c].unique()))
    s=s.astype(str); st=s[s.str.contains("stochastic")]; j=st.str.extract(r"_j(\d+)")[0].dropna().astype(int)
    print("   ",c,"unique",len(s),"stochastic",len(st),"with j",len(j),"max j",j.max() if len(j) else None, "| all max", s.str.extract(r"_j(\d+)")[0].dropna().astype(int).max())
