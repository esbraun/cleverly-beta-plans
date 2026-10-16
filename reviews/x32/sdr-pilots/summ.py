import pandas as pd, json, glob, numpy as np
from tests.studies import ltmle_repeated_law as law
from tests.studies.sdr_repeated_properties import EFFICIENCY_SD
from tests.studies.canonical_ltmle_repeated import TRUTH, label_estimand
rows=[json.loads(l) for f in glob.glob('scale_*.jsonl') for l in open(f)]
d=pd.DataFrame(rows)
g=d.groupby(['kind','label','n'])
out=g.agg(draws=('est','size'),sd=('est','std'),se=('se','mean'),bias=('est','mean')).reset_index()
out['ratio']=out.se/out.sd
out['se_vs_eif']=out.se*np.sqrt(out.n)/out.label.map(EFFICIENCY_SD)
out['sd_vs_eif']=out.sd*np.sqrt(out.n)/out.label.map(EFFICIENCY_SD)
out['ratio_ci']=out.ratio/np.sqrt(2*(out.draws-1))*1.96
print(out.drop(columns='bias').round(4).to_string())
