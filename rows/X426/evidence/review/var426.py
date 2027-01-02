import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import os,pandas as pd
from tests.studies import mar_hidden as s
j,a,b=map(int,sys.argv[1:4]); R=[]
for i in range(a,b):
    for V in ("","m","ud","md"):
        os.environ["VV"]=V
        R+=[[V]+z for z in s.one(j,i,True)]
pd.DataFrame(R).to_csv(f"v426-{j}-{a}.csv",index=False)
