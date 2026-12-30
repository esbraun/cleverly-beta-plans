import warnings; warnings.filterwarnings('ignore')
import sys
from tests.unit.test_ipsi_e2e import IPSI,LONGITUDINAL_NODES,TILTS,longitudinal_learners,make_longitudinal
d,_=make_longitudinal(n=400,seed=0); d=d.iloc[:120]
k="ate_regimen[odds x2 vs natural course]"
def show(l,e):
    b=e.bootstrap
    print(l,'| flag',bool(e._flag),e.support.label,'| boot',b and (b.diagnostic,b.support.label,b.support.reason[:160]))
for rep in (1,2):
    try:
        f=IPSI(TILTS,**longitudinal_learners(n_bootstrap=24,simultaneous=True),**({'repeats':rep} if rep>1 else {})).fit(d,outcome='Y',**LONGITUDINAL_NODES)
    except Exception as ex: print(rep,'RAISES',str(ex)[:300]); continue
    show(f'rep{rep}',f[k]); 
    try: show(' 2x',f.contrast(lambda v:2*v[0],[k],name='d'))
    except Exception as ex: print('RAISES',str(ex)[:300])
    names=[n for n in f.estimates if n.startswith('ey')]; a=[n for n in names if 'x2' in n][0]; b=[n for n in names if 'natural' in n][0]
    show(' diff',f.contrast(lambda v:v[0]-v[1],[a,b],name='d'))
    print(' cov',f.covariance([k,a])[0,0]**.5, f[k].std_error)
    s=str(f.summary()); i=s.find('Few of the rows'); print(s[max(0,i-300):i+400] if i>0 else 'no reason in summary')
    p=f[k].to_dict(); print({q:p[q] for q in p if 'std' in q or 'support' in q or 'source' in q})
