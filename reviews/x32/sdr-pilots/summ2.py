import pandas as pd, json, glob, numpy as np
from tests.studies import ltmle_repeated_law as law
from tests.studies.sdr_repeated_properties import efficiency_sd
rows=[json.loads(l) for f in glob.glob('scale_*.jsonl') for l in open(f)]
d=pd.DataFrame(rows)
out=d.groupby(['kind','label','n']).agg(draws=('est','size'),sd=('est','std'),se=('se','mean')).reset_index()
out['ratio']=out.se/out.sd
eif=lambda r: efficiency_sd(law.CONTINUOUS if r.kind=='sdr_c6' else law.BINARY, r.label)
out['se_vs_eif']=out.se*np.sqrt(out.n)/out.apply(eif,axis=1)
out['sd_vs_eif']=out.sd*np.sqrt(out.n)/out.apply(eif,axis=1)
print(out[out.kind!='sdr_glmq'].round(4).to_string())
print(out[out.kind=='sdr_glmq'].groupby('n')[['ratio','se_vs_eif']].agg(['min','max']).round(3))
