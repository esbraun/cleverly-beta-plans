from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve()==Path.cwd()/"src/cleverly/__init__.py"
print(Path.cwd().name,"src/cleverly/__init__.py")
from tests.unit.test_measured_targets import _study
from cleverly.longitudinal import estimator
original=estimator._FitWidths.label
def dump(es):
    e=es["ate_regimen[rule vs never @ t=3]"]
    s=getattr(e.support,"_ordinary",e.support)
    print("record",s.label,s.reason[:100],s.row,"width",s.width and (s.width.kind,s.width.interval,s.width.ratios[0].row),"shown",e.support.label)
def inspect(self,es):
    dump(es)
    es=original(self,es)
    dump(es)
    return es
estimator._FitWidths.label=inspect
dump(_study("G63.multinode.in_sample").estimates)
