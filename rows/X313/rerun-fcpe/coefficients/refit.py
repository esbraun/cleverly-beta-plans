import sys,os,time,glob,warnings,signal; sys.path.insert(0,'/home/user/cleverly-tmle'); warnings.filterwarnings('ignore')
import pandas as pd
from tests.studies import few_cluster_point_estimands as S
T=[l.split(',') for l in open(sys.argv[1]).read().split()]   # fit,law,option,J,R
ALL=S.CONFIGURATIONS
for f,law,o,J,R in T:
    d=f'/tmp/deep2/{f}__{law}__{o}__{J}'; done=f'{d}.{R}'
    if os.path.exists(done): continue
    try: fd=os.open(done+'.lock',os.O_CREAT|os.O_EXCL)
    except FileExistsError: continue
    k=(law,o,int(J)); assert k in S.keys(),k
    S.CONFIGURATIONS={f:ALL[f]}
    r=S.key_rows(k,stream='property',replicates=int(R),checkpoint=d)
    r.attrs['lost'].to_csv(d+f'.{R}.lost.csv',index=False) if isinstance(r.attrs.get('lost'),pd.DataFrame) else None
    r.to_parquet(done); print(f,k,R,len(r),time.process_time(),flush=True)
