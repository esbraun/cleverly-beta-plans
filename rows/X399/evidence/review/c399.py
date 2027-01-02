import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import pandas as pd
from tests.studies import x399 as s
j,a,b=map(int,sys.argv[1:4]); pd.DataFrame([z for i in range(a,b) for z in s.draw(j,i,True)]).to_csv(f"c399-{j}-{a}.csv",index=False)
