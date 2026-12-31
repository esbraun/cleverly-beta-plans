import os,sys,math,csv,time,warnings; warnings.filterwarnings('ignore')
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),*os.environ.get('REPLAY','').split(':')]
import numpy as np, pandas as pd, streams, worst as W
from importlib import import_module
from joblib import Parallel,delayed
from tests.studies.evidence import property_failures as pf, performance as PF
from tests.studies.evidence.inference import clopper_pearson
from tests.studies.evidence.seeds import stream_seed
p1=1-.01**(1/400)
def study(slug):
    warnings.filterwarnings('ignore')
    m,p=streams.modules[slug]; M=import_module('tests.studies.'+m);P=import_module('tests.studies.'+p);rec=M.STUDY;A=rec.artifacts
    G=[g for g in streams.gates() if g['study']==slug and g['state']=='wait' and g['class']=='B' and g['gate']!='report']
    out=[]
    if not G or slug=='thin-node-supplement': return out
    S=pd.read_csv(A/'properties.csv') if (A/'properties.csv').exists() else pd.DataFrame()
    R=None;Q=None
    for g in G:
        t=time.time()
        prim=g['stream']=='study' or (g['family'] in rec.scenarios and g['stream']==g['family'])
        n=int(g['draws'] or 0)
        try:
            if prim and g['gate']=='performance':
                if Q is None: Q=pd.read_parquet(A/'replicates.parquet')
                T=pd.read_csv(A/'performance-tests.csv')
                q=Q[(Q.scenario==g['family'])&(Q.estimand==g['cell'])]
                imp=[i for i in q.implementation.unique() if i.startswith('cleverly')]
                for i in imp[:1]:
                    x=q[q.implementation==i]; key=(i,g['family'],g['cell']); seed=stream_seed(rec,'performance',*key)
                    k=math.ceil(p1*len(x)); b=PF._cell((rec,x,key,seed))
                    truth=x.truth.to_numpy() if rec.truth_varies_by_replicate else PF.truth_on_inference_scale(g['cell'],float(x.truth.iloc[0]),str(x.inference_scale.iloc[0]))
                    e=x.inference_estimate.to_numpy(float)-truth; se=x.std_error.to_numpy(float); c=x.covered.to_numpy(float)
                    rm=W.removals(e,se,k); rm['hits']=np.argsort(-c,kind='stable')[:k]
                    flags={}
                    for nm,r in rm.items():
                        keep=np.ones(len(x),bool);keep[r]=False
                        v=PF._cell((rec,x[keep],key,seed)); flags[nm]=(v['bias_equivalent'],v['coverage_valid'],v['se_calibrated'],v['passed'])
                    po=b.get('point_only',False) or b.get('reported',False)
                    bi=all(f[0] for f in flags.values()); co=flags['hits'][1]; sc=all(f[2] for f in flags.values())
                    miss=clopper_pearson(int(c.sum())-min(k,int(c.sum())),len(x),confidence_level=rec.margins.confidence_level).low>=rec.margins.coverage_floor
                    ok=bi and (po or (co and sc and miss)) or b.get('reported',False)
                    out.append((slug,g['family'],g['cell'],'performance',len(x),k,b['passed'],ok,f'bias {bi} cov {co and miss} se {sc}',round(time.time()-t,1)))
                continue
            rows=S.loc[(S.property==g['family'])&(S.cell==g['cell'])] if len(S) else S
            if prim or len(rows)!=1: out.append((slug,g['family'],g['cell'],g['gate'],n,0,'',None,'other reader',0));continue
            if R is None: R=pf.summary_rows(P,pd.read_parquet(A/'property-replicates.parquet'))
            row=rows.iloc[0]; x=pf.cell_frame(R,g['family'],g['cell']); k=math.ceil(p1*len(x))
            o=W.omit(rec,P,x,S,row,k)
            if o is None: out.append((slug,g['family'],g['cell'],g['gate'],len(x),k,row.passed,None,'no rule',0));continue
            base=all(v[2]==v[3] for v in o.values() if v[1] is not None)
            st=None if any(v[1] is None for v in o.values()) else all(v[1] for v in o.values())
            out.append((slug,g['family'],g['cell'],g['role'],len(x),k,row.passed,st,';'.join(f'{a}:{v[0]}:{v[1]}' for a,v in o.items())+('' if base else ' BASE DIFFERS'),round(time.time()-t,1)))
        except Exception as ex: out.append((slug,g['family'],g['cell'],g['gate'],n,0,'',None,'ERR '+type(ex).__name__+' '+str(ex)[:120],0))
    return out
slugs=[s for s in streams.modules]
with open('worst-cases.csv','w') as f:
    w=csv.writer(f);w.writerow('study family cell role n k passed worst detail sec'.split())
    for o in Parallel(n_jobs=4,return_as='generator_unordered')(delayed(study)(s) for s in slugs):
        w.writerows(o); f.flush()
print('done')
