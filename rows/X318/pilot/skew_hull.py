import json,glob,numpy as np
from scipy.stats import t
for law in ('equal','skew'):
    R=[json.loads(l) for f in glob.glob(f'/tmp/x318p/acc_{law}-*.jsonl') for l in open(f)]; R=[r for r in R if 'K' in r]
    for s in ('first','modifier','contrast'):
        a=np.array([[r[s][i] for i in (0,1,3,6)] for r in R],float); e,se,ac,d=a.T; q=t.ppf(.975,d); K=2*1.959964**2+1
        lo,hi=se*np.maximum(q,q-ac*K),se*np.maximum(q,q+ac*K); T=np.where(e>0,e/lo,-e/hi)
        print(law,len(R),s,'t',round(np.mean(abs(e/se)<=q),4),'t+skew hull',round(np.mean(T<=1),4),'width x',round(np.mean((lo+hi)/(2*q*se)),3))
