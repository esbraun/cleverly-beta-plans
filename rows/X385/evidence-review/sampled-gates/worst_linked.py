import os,sys,warnings,csv; warnings.filterwarnings('ignore')
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),*os.environ.get('REPLAY','').split(':')]
import pandas as pd, streams, worst as W
from importlib import import_module
from joblib import Parallel,delayed
from tests.studies.evidence import property_failures as pf
p1=1-.01**(1/400)
def study(slug):
    m,p=streams.modules[slug]; M=import_module('tests.studies.'+m);P=import_module('tests.studies.'+p);rec=M.STUDY;A=rec.artifacts;out=[]
    if not (A/'properties.csv').exists(): return out
    S=pd.read_csv(A/'properties.csv'); R=None
    for g in streams.gates():
        if g['study']!=slug or g['state']!='wait' or g['class']!='B' or g['gate']=='report': continue
        rows=S.loc[(S.property==g['family'])&(S.cell==g['cell'])]
        rule=pf.rule_for(g['family'],P)
        if len(rows)!=1 or rule is None: continue
        row=rows.iloc[0]
        try:
            ctx=pf.Context(rec,pd.DataFrame(),S,{},pf.module_groups(P))
            if not any(c.statistic in ('S12','S6') and c.applies(ctx,row) for c in rule.clauses): continue
            if R is None: R=pf.summary_rows(P,pd.read_parquet(A/'property-replicates.parquet'))
            for n,v in W.linked(rec,P,R,S,row,p1).items(): out.append((slug,g['family'],g['cell'],n,*v))
        except Exception as e: out.append((slug,g['family'],g['cell'],'ERR '+type(e).__name__+str(e)[:150]))
    return out
rows=[r for o in Parallel(n_jobs=3)(delayed(study)(s) for s in streams.modules) for r in o]
csv.writer(open('linked.csv','w')).writerows(rows)
from collections import Counter
print(Counter((r[4:] if len(r)>4 else r[3]) for r in rows))
