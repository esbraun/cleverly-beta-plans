"""From BASE raw tables, with no study or library imports. Run in tmle."""
from pathlib import Path
from hashlib import blake2b
import json
import numpy as np
import pandas as pd
from scipy.stats import binomtest, t

out=[]
def cp(v):
    z=binomtest(int(v.sum()),len(v)).proportion_ci(.99)
    return z.low,z.high

def stream(*names):
    key=blake2b('\x1f'.join(names).encode(),digest_size=8).digest()
    return int(np.random.SeedSequence(root,spawn_key=(int.from_bytes(key,'big'),)).generate_state(1)[0])

def sample(seed,x,y=None):
    rng=np.random.default_rng(seed)
    for _ in range(100):
        take=rng.integers(len(x),size=(100,len(x)))
        yield x[take].mean(1), None if y is None else y[take].std(1,ddof=1)

def bounds(x):
    return np.quantile(x,[.005,.995])

def gate(k,v):
    assert k not in results,k
    results[k]=bool(v)

def coverage(k,b):
    a=b[b.withheld==0]
    control=k in ('half_hidden','two_stochastic')
    floor=k in ('hidden_side','empty_side','graded_pair','two_parts','tied_parts','low_correlation')
    prefix='none_' if k in ('policy_pair','none_hidden','half_hidden','two_stochastic') else ''
    l,h=cp(b[prefix+'covered'].fillna(int(control)))
    gate(k,l<.92 if control else l>=.92)
    if floor:gate(k+'__none',cp(b.none_covered.fillna(1))[0]<.92)
    if not (control or floor):
        gate(k+'__ceiling',h<=.98)
        for side in ('below','above'):gate(k+'__'+side,cp(b[prefix+side])[0]<=.04)
    if k=='low_correlation':gate(k+'__mover',cp(a.mover_covered)[0]<.92)
    if k=='two_stochastic':gate(k+'__plain',cp(a.plain_covered)[0]<.92)
    if k in ('hidden_side','two_ways'):gate(k+'__length',(a.length/a.none_length).mean()<=(1.5 if floor else 1.03))
    if k=='small_tilt':gate(k+'__length',a.mover_length.mean()>1.5*a.length.mean())
    if k in ('rare_tilt','rare_tilt_down'):gate(k+'__mover',cp(a.mover_above if k.endswith('down') else a.mover_below)[0]>.04)
    if k=='thin_tilt':
        for col,limit in [('wald_above',.015),('reverse_above',.010)]:
            x=a[col].to_numpy(float)-a.above.to_numpy(float)
            gate(k+'__'+col,bounds(np.concatenate([z for z,_ in sample(stream('paired',k,col),x)]))[0]>limit)

def ratio(k,b,seed,arm=None):
    reps=list(sample(seed,b.std_error.to_numpy(),b.estimate.to_numpy()))
    se,sd=map(np.concatenate,zip(*reps))
    l,h=bounds(se/sd)
    if arm is None:return l>=.8 and h<=1.2
    scale=np.sqrt(2000)/dict(contrast=1.040459291567862,rule=1.0190486645050654,policy=.5971976439285317,risk=.7482681798366397)[k.split('__')[0].split('_')[-1]]
    if arm=='noise_control':return bounds(sd*scale)[0]>1.1
    if arm=='shrunken_se_control':return h<.93
    return l>=.93 and h<=1.07 and all(bounds(x*scale)[0]>=.90 and bounds(x*scale)[1]<=1.10 for x in (sd,se))

def bias(b,positive=True):
    x=b.estimate-b.truth
    v=abs(x.mean())/x.std()
    width=t.ppf(.995,len(b)-1)/np.sqrt(len(b))
    return v+width<=.25 if positive else v-width>.25

def hazard():
    for k,b in primary.groupby('estimand'):
        ok=ratio(k,b,stream('performance','cleverly','multinode',k))
        gate('multinode/'+k,ok and bias(b) and cp(b.covered)[0]>=.9)
    p=pd.read_parquet(d/'property-replicates.parquet')
    for (f,k),b in p.groupby(['property','cell']):
        if f=='iterated_mean_difference':continue
        a,z=k.split('__')
        pos=b.role.iloc[0]=='positive'
        l,h=cp(b.covered)
        r=b.std_error.mean()/b.estimate.std()
        if f=='interval_calibration':ok=ratio(k,b,stream(f,k),z) and (not pos or (l>=.92 and h<=.98))
        elif f=='simultaneous_coverage':ok=(l>=.92 and h<=.98) if pos else h<.95
        elif f=='double_robustness':ok=bias(b,pos) and .1<=r<=10
        elif f=='root_n_and_efficiency':ok=(bias(b) and l>=.9 and .8<=r<=1.2) if pos else (h<.95 or l>=.9)
        elif f=='power':ok=cp(b.rejected)[0]>=.8
        elif f=='targeting_necessity':
            u=p[p.property==f]
            v=u[u.role=='positive']
            w=u[u.role=='control']
            ok=bias(v) and bias(w,False) and abs(v.estimate.mean()-w.estimate.mean())>=.25*v.estimate.std()
        else:raise ValueError(f)
        gate(f+'/'+k,ok)
    for a in ['multinode_contrast','multinode_policy']:
        for z in ['empirical_sd','reported_se']:
            seeds=np.random.SeedSequence(stream('root_n_rate',a,z)).spawn(3)
            s=[]
            for j,n in enumerate([1000,2000,8000]):
                b=p[p.cell==a+'__n_'+str(n)]
                s.append(np.concatenate([x if z=='reported_se' else y for x,y in sample(seeds[j],b.std_error.to_numpy(),b.estimate.to_numpy())]))
            l,h=bounds(np.polyfit(np.log([1,2,8]),np.log(s),1)[0])
            gate('root_n_rate/'+a+'__'+z,l>=-.625 and h<=-.375 and h<-.25)

for c in (True,False):
    d=Path('../base/tests/canonical')/('correlated_contrast_interval' if c else 'hazard_time_varying_multinode')
    config=json.loads((d/'manifest.json').read_text())['configuration']
    root=config['resampling_seed']
    results={}
    primary=pd.read_parquet(d/'replicates.parquet')
    detail=pd.read_parquet(d/'details.parquet')
    for s in config['fit_sets']:
        f,k=s['family'],s['label']
        group=f+'-'+k
        if c:b=primary[primary.scenario==k]
        elif f=='primary':b=primary
        else:
            p=pd.read_parquet(d/'property-replicates.parquet',columns=['property','cell','replicate'])
            b=p[p.property==f]
            if f=='interval_calibration':b=b[b.cell.str.startswith(k+'_')]
            elif f!='iterated_mean_difference':b=b[b.cell.str.endswith('__'+k)]
        gate(group+'__failure_bound',s['count']-b.replicate.nunique()<=s['count']//100)
    for k,b in detail.groupby('cell'):
        band=k=='simultaneous_coverage'
        shown=b.shown if band else ((b.lo<=b.truth)&(b.truth<=b.hi))
        if k in ('half_hidden','two_stochastic','primary_rule','primary_policy') or band:gate(k+'__reported',cp(shown)[0]>=.92)
        if k=='none_hidden':gate(k+'__flag_share',cp(b.flag)[1]<=.45)
        limits=dict(none_hidden=1.25,policy_pair=1.10,multinode_rule=1.50,multinode_policy=1.35,crossfit_policy=1.40)
        if k in limits:
            r=b.reported/b.se
            gate(k+'__length',r.mean()+t.ppf(.995,len(r)-1)*r.sem()<=limits[k])
        if k in limits or k=='half_hidden' or band:
            use=shown[b.flag.eq(False) if c else b.label.eq('supported')]
            gate(k+('__unflagged' if c else '__supported'),len(use)>=2000 and cp(use)[0]>=.92)
        if c or k in limits:
            a=b[(b.rep<200)&(b.lost==0)]
            gate(k+'__parts',len(a)>0 and a.parts.eq(True).all())
    if c:
        for k,b in primary.groupby('scenario'):coverage(k,b)
    else:hazard()
    expected=pd.read_csv(d/'gates.csv').dropna(subset=['passed']).set_index('cell').passed.to_dict()
    out.append(d.name+' '+str(len(results))+' differences '+str(set(expected.items())^set(results.items())))
    print(out[-1],flush=True)
    assert expected==results
Path(__file__).with_suffix('.txt').write_text('\n'.join(out)+'\n',newline='\n')
