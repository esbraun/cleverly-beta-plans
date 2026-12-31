"""Only the affected floor fixtures. Run from base, then tmle."""
from pathlib import Path
import json,struct,warnings
import cleverly
from tests.unit import test_estimand_floors as F

root=Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(root/'src')
print(root.name+'/src/cleverly/__init__.py')
warnings.simplefilter('ignore')
data={}
def capture(tag,r):
    for name,value in r.estimates.items():
        shown=value.supplies_inference
        bits=[struct.pack('>d',x).hex() for x in [value.psi,value.plugin_std_error,*(value.ci if shown else [])]]
        data[tag+' '+name]=dict(bits=bits,status=value.inference,support=value.support.label,
                                floor=value.estimand_floor,reason=value.floor_reason)
capture('point',F.TestTheRegimeShares.fit(39))
capture('G07',F.ltmle_fit(39))
design=F.law.DESIGNS_BY_NAME['k2_l2_none_competing']
opts=F.law.columns(design)
for family in ('ltmle_in_sample','ltmle_cross_fitted'):
    capture(family,F.working_models.subject(design,39,f'{family}_estimated_log').fit(
        F.law.draw(design,39,'equal40',4),id=F.law.ID,**opts))
here=Path(__file__).parent
(here/('labels-'+root.name+'.json')).write_text(json.dumps(data,indent=2)+'\n',newline='\n')
print(len(data),'estimates')
if root.name=='tmle':
    old=json.loads((here/'labels-base.json').read_text())
    assert data.keys()==old.keys()
    for k,v in data.items():
        assert v['bits']==old[k]['bits'],(k,v,old[k])
        if v!=old[k]:print(k,old[k]['floor'],v['floor'],old[k]['status'],v['status'],old[k]['support'],v['support'],v['reason'])
    print(sum(len(v['bits'])==4 for v in data.values()),'intervals, binary64 PASS')
