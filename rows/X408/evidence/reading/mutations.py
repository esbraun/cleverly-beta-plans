"""Run after parent.ps1. Change only in-memory copies, never the saved data."""
from rows import c,w,controls,Counter,RUNS,root
from copy import deepcopy
import math
def triple(method,part,i):
    rows=[c.read(''.join(p.read_text(encoding='utf8') for p in sorted((root/'scratch').glob(f'{method}-{part}-{i}-{run}.*.txt')))) for run in RUNS]
    def check(data,verbose=False):
        n,worst=Counter(),Counter()
        c.compare_rows(data,method,part,i,'test','dev',n,worst)
        if verbose:print(method,part,i,n,worst)
    check(rows,True)
    return rows,check

def expect_fail(fn):
    try:fn()
    except (KeyError,TypeError,AssertionError):return
    raise AssertionError('negative control survived')

for job in [('iterated_mean',0,50),('iterated_mean',1,39),('iterated_mean',0,3),('hazard',0,3),('hazard',0,1)]:
    triple(*job)
normal,_=triple('iterated_mean',0,0)
controls(normal)
triple('iterated_mean',1,50)
r,check=triple('iterated_mean',0,39)
zero=r[0]['causes']['functions']['rmst']['off']
n=r[0]['input']['n']
assert zero['se']==0 and zero['display']['p_value']=='NaN'
for k in ('ci_lower','ci_upper','p_value'):
    a=deepcopy(zero)
    del a['display'][k]
    expect_fail(lambda:c.validate(a,n))
for k in ('ci_lower','ci_upper'):
    a=deepcopy(zero)
    a['display'][k]=math.nextafter(a['psi'],2)
    expect_fail(lambda:c.validate(a,n))
for k in ('ci_lower','ci_upper'):
    expect_fail(lambda:w.display(k,math.nan))
for value in (math.inf,-math.inf):
    expect_fail(lambda:w.display('p_value',value))
assert w.display('p_value',math.nan)=='NaN'
a=deepcopy(zero)
a['se']=a['display']['std_err']=math.nextafter(0,1)
expect_fail(lambda:c.validate(a,n))
assert 'p_value' not in r[-1]['causes']['functions']['rmst']['on']['display']
def change_test(row):
    for tag in ('off','on'):
        e=row['causes']['functions']['rmst'][tag]
        if e['shown']:e['display']['p_value']=0.25
a=deepcopy(r)
change_test(a[-1])
expect_fail(lambda:check(a))
for row in a[:2]:change_test(row)
check(a)
print('accepted common finite p at zero (illustrates scope of differential check)')
r,check=triple('hazard',0,0)
for case in ['diagnostic','test']:
    a=deepcopy(r)
    if case=='diagnostic':
        fit=a[-1]['any']
        f=fit['functions']['T']
        vals=[fit['estimates']['risk_regimen[one @ t=3]'],f['off'],f['on']]
        for e in vals:
            assert e['display']['plugin_interval_lower']=='NaN'
            e['display']['plugin_interval_lower']=0.9
            e['display']['plugin_interval_upper']=1.0
    else:
        vals=list(a[-1]['causes']['functions']['T'].values())
        for e in vals:
            if e['shown']:
                assert e['display']['p_value']==0
                e['display']['p_value']=0.75
    expect_fail(lambda:check(a))
    for e in vals:
        e['display']['psi']=e['psi']=math.nextafter(e['psi'],math.inf)
    check(a,True)
    print('accepted',case)
# Exercise the new exception at pair level with a controlled zero-SE fixture.
# Base is the real collapsed iterated-mean result above, tested under hazard tolerance.
a=deepcopy(zero)
a['display']['p_value']=0.25
for e in (zero,a):c.validate(e,n)
expect_fail(lambda:c.gaps('hazard',zero,a,Counter()))
for k in ['psi','ci_lower','ci_upper']:a['display'][k]=math.nextafter(a['psi'],2)
a['psi']=a['display']['psi']
c.validate(a,n)
c.gaps('hazard',zero,a,Counter())
expect_fail(lambda:c.gaps('iterated_mean',zero,a,Counter()))
print('hazard pair accepted NaN vs finite at zero after one ULP, iterated mean rejected')

# Same display bypass on a non-full iterated-mean row within the relative tolerance.
r,check=triple('iterated_mean',0,3)
a=deepcopy(r)
f=a[-1]['causes']['functions']['T']
assert all(f[k]['shown'] and f[k]['se']>0 for k in ('on','off'))
for k in ('on','off'):
    assert f[k]['display']['p_value']!=0.75
    f[k]['display']['p_value']=0.75
expect_fail(lambda:check(a))
for e in f.values():
    e['psi']=e['display']['psi']=math.nextafter(e['psi'],math.inf)
check(a,True)
print('accepted non-full iterated mean p-value change')
