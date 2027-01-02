import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import pandas as pd
from tests.studies import mar_hidden as s
j,a,b=map(int,sys.argv[1:4]); d=pd.DataFrame([z for i in range(a,b) for z in s.one(j,i,True)]); d.to_csv(f"c426-{j}-{a}.csv",index=False)
