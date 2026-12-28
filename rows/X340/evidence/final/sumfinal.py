"""sumfinal.py DIR...: per study and cell, the plan intervals that the final rule newly withholds or newly shows."""
import glob,sys
import pandas as pd
for f in sorted(f for d in sys.argv[1:] for f in glob.glob(d+"/*.parquet")):
    d=pd.read_parquet(f); w=d.status=="truncated_cumulative_plugin"; old=d.old.astype(bool)
    d=d.assign(new=w&~old,shown=~w&old,withheld=w)
    g=d.groupby(["label","cell","name"]).agg(draws=("rep","nunique"),fits=("R","size"),new=("new","sum"),newly_shown=("shown","sum"),withheld=("withheld","sum")).reset_index()
    print(f,len(d)); print(g[(g.new>0)|(g.newly_shown>0)].to_string())
