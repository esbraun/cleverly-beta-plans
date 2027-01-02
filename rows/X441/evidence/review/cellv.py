import sys; v,j,a,n,tag=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5]; sys.path[:0]=[f"/tmp/x399/w5/{v}"]
import importlib.util,pandas as pd,time
spec=importlib.util.spec_from_file_location("mh","/tmp/x399/w5/mhv.py"); s=importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
t=time.time(); R=[]; i=a
while i<a+n and time.time()-t<88: R+=s.one(j,i,True); i+=1
pd.DataFrame(R).to_csv(f"/tmp/x399/w5/v-{tag}-{v}-{a}.csv",index=False)
