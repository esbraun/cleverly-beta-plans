"""Exercise the section 4 witnesses against wrong returns in memory. No registered sample."""
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import traceback
import numpy as np
import cleverly
from tests.unit import test_correlated_contrast_interval as c,test_hidden_flag as h
from cleverly.inference._hidden import _groups
from cleverly.inference.influence import ParameterEstimate as E
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
warnings.simplefilter('ignore')
out=[]
def probe(name,fn,owner,attr,mutant):
    fn()
    try:
        with patch.object(owner,attr,mutant):
            fn()
    except AssertionError as e:
        site=traceback.extract_tb(e.__traceback__)[-1]
        assert site.name==fn.__name__,site
    else:raise AssertionError(name)
    fn()
    out.append(f'T{len(out)+1} {fn.__name__}:{site.lineno} {name} PASS RED PASS')
    print(out[-1],flush=True)
    Path(__file__).with_suffix('.txt').write_text('\n'.join(out)+'\n',newline='\n')
ci=E.ci.fget
scale=E.interval_scale.fget
std=E.std_error.fget
end=c.interval_reference
rep=c.replace
cov=c.estimate_covariance
two=h._two
mover=property(lambda e:c._mover_of(e) if e.components else ci(e))
probe('read MOVER for the tilt',c.test_scale_identity,E,'ci',mover)
probe('read MOVER for both odds ratios',c.test_both_faults,E,'ci',mover)
probe('compare row positions only',c.test_indexed_rows,c.PolicyRecord,'shared',lambda a,b:len(a.population.rows)>0 and len(b.population.rows)>0)
probe('drop stopping margin',c.test_options,c,'interval_reference',lambda e,**kw:end(e))
probe('lose added variance at an endpoint',c.test_endpoints,c,'interval_reference',lambda e,**kw:end(rep(e,components=None),**kw))
probe('ignore tested null',c.test_inversion,E,'wald_test',lambda e,**kw:SimpleNamespace(pvalue=1.0))
probe('reverse skew direction',c.test_sign,E,'ci',property(lambda e:tuple(2*e.psi-x for x in ci(e)[::-1])))
probe('drop correlation branch',c.test_choice,E,'interval_scale',property(lambda e:'mover' if e.components else scale(e)))
def lose_reason(e,**kw):
    result=rep(e,**kw)
    if 'n_clusters' in kw:object.__setattr__(result,'support',e.support)
    return result
probe('reuse prior support when policies agree',c.test_no_gap,c,'replace',lose_reason)
probe('cache previous components',c.test_live_components,c,'replace',lambda e,**kw:rep(e,**{k:v for k,v in kw.items() if k!='components'}))
def plain(a,b,alpha):
    n=len(a.population.rows)
    return sum(max(0,bound-np.sum(v**2)/n**2) for _,_,v,bound in _groups(a,b,alpha))
probe('plain residual squares without cancellation',c.test_cancellation,c,'hidden_variance',plain)
probe('curve-only covariance diagonal',c.test_bands,c,'estimate_covariance',lambda items,*a:cov({k:rep(v,components=None) for k,v in items.items()},*a))
baseline_part=c._pair()._added
probe('add both supplements',c.test_supplements,E,'std_error',property(lambda e:np.sqrt(e.variance+baseline_part) if e.node is not None else std(e)))
def lose_part(f):
    item=two(f)
    if item._flag:object.__setattr__(item,'_added',0.)
    return item
probe('drop part and keep flag',h.test_flag_limit,h,'_two',lose_part)
