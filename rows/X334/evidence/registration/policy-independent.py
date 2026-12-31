"""From tmle. Only raw data, declarations and standard statistical primitives."""
from pathlib import Path
import hashlib,json
import pandas as pd
import numpy as np
from scipy.stats import binomtest, t, norm

d=Path('../base/tests/canonical/mtp_policy_variance')
cfg=json.loads((d/'manifest.json').read_text())['configuration']
primary,props,detail=[pd.read_parquet(d/(k+'.parquet')) for k in ('replicates','property-replicates','details')]
answers={}
def gate(key,ok):
    assert key not in answers
    answers[key]=bool(ok)

def cp(x):
    return binomtest(int(x.sum()),len(x)).proportion_ci(.99)

def bias(b):
    err=b.estimate-b.truth
    return abs(err.mean())+t.isf(.005,len(b)-1)*err.sem() <= .25*err.std()

def ratio(b,*key):
    h=hashlib.blake2b('\x1f'.join(key).encode(),digest_size=8)
    seed=np.random.SeedSequence(cfg['resampling_seed'],spawn_key=(int(h.hexdigest(),16),))
    gen=np.random.default_rng(seed.generate_state(1)[0])
    x,y=b.std_error.to_numpy(),b.estimate.to_numpy()
    z=[]
    for j in range(100):
        sample=gen.integers(len(b),size=(100,len(b)))
        z.extend(x[sample].mean(1)/y[sample].std(1,ddof=1))
    return np.quantile(z,[.005,.995])

for spec in cfg['fit_sets']:
    f,k,n=map(spec.get,('family','label','count'))
    b=primary[primary.scenario==k] if f=='primary' else props[(props.property==f)&props.cell.str.startswith(k+'__')]
    counts=b.groupby('estimand' if f=='primary' else 'cell').replicate.nunique()
    assert len(counts) and counts.eq(n).all(),k
    gate(f+'-'+k+'__failure_bound',n-counts.min()<=n//100)

for (s,k),b in primary.groupby(['scenario','estimand']):
    if s.endswith('_policy'):continue
    l,h=ratio(b,'performance',b.implementation.iloc[0],s,k)
    gate(s+'/'+k,bias(b) and cp(b.covered).low>=.90 and .1<=l<=h<=10)
    hit=(b.estimate-b.truth).abs()<=norm.isf(.025)*.65*b.std_error
    gate(s+'/'+k+'__coverage_floor_control',cp(hit).high<.90)

for (f,k),b in props.groupby(['property','cell']):
    if b.role.iloc[0]=='diagnostic':continue
    a,z=cp(b.covered)
    kind=k.split('__')[-1]
    if kind=='coverage_floor_control':ok=z<.90
    elif kind=='wald':ok=z<.95
    else:
        l,h=ratio(b,f,k)
        if kind=='option':
            ok=bias(b) and a>=.90 and .93<=l<=1.25 and ('tau5' not in k or z>=.95)
        elif kind=='correctly_specified':ok=.93<=l<=h<=1.07 and .92<=a<=z<=.98
        elif kind=='inflated_se_control':ok=l>1.25
        else:
            assert kind in ('shrunken_se_control','noise_control')
            ok=h<.93
    gate(f+'/'+k,ok)

for k,b in detail.groupby('cell'):
    if not k.startswith(('pricing_ltmle_tau5','pricing_sdr_tau5','boundaries_')):continue
    shown=b.truth.between(b.lo,b.hi)
    gate(k+'__reported',cp(shown).low>=.92)
    u=k.startswith('pricing_ltmle')
    selected=shown[~b.flag if u else b.label=='supported']
    gate(k+('__unflagged' if u else '__supported'),len(selected)>=2000 and cp(selected).low>=.92)
    r=b.reported/b.se
    gate(k+'__length',r.mean()+t.isf(.005,len(r)-1)*r.sem()<=(1.35 if 'tau5' in k else 1.10))
    parts=b.loc[b.rep<200,'parts']
    gate(k+'__parts',len(parts)==200 and parts.eq(True).all())
expected=pd.read_csv(d/'gates.csv').dropna(subset='passed').set_index('cell',verify_integrity=True).passed.to_dict()
out=f'{len(answers)} decisions, {sum(answers.values())} passed, differences {expected.items() ^ answers.items()}'
print(out)
assert answers==expected
Path(__file__).with_suffix('.txt').write_text(out+'\n',newline='\n')
