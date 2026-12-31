"""Exercise the decision from paired fits, including the effect on downstream reads."""
from dataclasses import dataclass,replace
from io import BytesIO
from cleverly.estimators.serialize import _write,_read
from cleverly.inference.multiplier import band_member
from cleverly.plotting._core import estimate_interval
from tests.unit.test_hidden_flag import _two
from tests.unit.test_correlated_contrast_interval import _pair
from tests.unit.test_constant_level import panel,fit
from prototype import eligible,constant
import warnings,numpy as np
warnings.filterwarnings('ignore')

@dataclass
class Result:
    value:object
    cause:str
    def band(self):return not self.cause and band_member(self.value)
    def downstream(self,item):
        return replace(item,inference=self.cause) if self.cause else item

def choose(on,off,can_read=True):
    if on.inference not in constant:return Result(on,'')
    if not can_read or not eligible(off):return Result(on,on.inference)
    return Result(off,on.inference)

for f,want in [(1.3,False),(1.3*(1+5e-10),False),(1.3*(1+2e-9),True)]:
    item=replace(_two(f),outcome_family='binomial')
    result=choose(replace(item,inference='constant_node_plugin'),item)
    print(f,result.value.inference,item._hidden,item._added)
    assert result.value.supplies_inference==want
m=replace(_pair(shared=False),outcome_family='binomial')
assert m.interval_scale=='mover' and not eligible(m)
print('MOVER rejected')
on,off=[fit(panel(0,True),binary=True,reference='never',off=v) for v in [False,True]]
name=next(k for k,v in on.estimates.items() if v.components)
x=choose(on[name],off[name])
assert x.value.supplies_inference and not x.band()
assert not choose(on[name],replace(off[name],inference='separated_score_plugin')).value.supplies_inference
assert not choose(on[name],off[name],False).value.supplies_inference
b=BytesIO()
import cloudpickle
cloudpickle.dump(x,b)
b.seek(0)
y=cloudpickle.load(b)
assert not y.band()
z=estimate_interval(y.value)
assert (z.lower,z.upper)==off[name].ci
assert (y.value.std_error,y.value.pvalue)==(off[name].std_error,off[name].pvalue)
for a in [off.contrast(lambda p:p[0]*100,[name]),off.contrast(lambda p:p[0]-p[1],[name,'ey_regimen[never]'])]:
    after=y.downstream(a)
    assert not after.supplies_inference and not estimate_interval(after).drawn
    print('derived',after.inference)
print('same saved endpoints',z.lower,z.upper,'band',y.band())
