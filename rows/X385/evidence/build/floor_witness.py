"""Actual lookups, one paired fixture and synthetic licensing inputs. No study loop."""
import csv
import inspect
import warnings
from pathlib import Path
from unittest.mock import patch

import cleverly
import numpy as np
import pytest
from cleverly import _inference_status as S, _longitudinal_floors as L
from cleverly.msm import MSM
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as D
from tests.unit import test_few_cluster_longitudinal_committed_record as longitudinal
from tests.unit import test_few_cluster_point_estimands_record as point

here=Path(__file__).resolve().parent
row=here.parents[1]
assert Path(cleverly.__file__).resolve().is_relative_to(Path('tmle/src').resolve())
print('tmle/src/cleverly/__init__.py')
with (row/'probes/rev4/entries.csv').open() as f:
    frozen={(r['family'],law.DESIGNS_BY_NAME[r['design']].package,r['kind']) for r in csv.DictReader(f)}
assert len(frozen)==281
reason='floor not verified for this version'
for f,d,k in frozen:
    assert S.estimand_interval_floor(f,k,design=d,longitudinal=True)==(40,S.UNMEASURED_ESTIMAND_STATUS,reason)
assert frozen<=S.UNMEASURED_LONGITUDINAL_ENTRIES
assert len(L.UNMEASURED_MODEL_ENTRIES)==60
assert len(S._UNMEASURED_POINT_ENTRIES)==9
for key in S._UNMEASURED_POINT_ENTRIES:
    assert S.estimand_interval_floor(*key,longitudinal=False)==(40,S.UNMEASURED_ESTIMAND_STATUS,reason)
for key,n in S._MEASURED_POINT_FLOORS.items():
    if key not in S._UNMEASURED_POINT_ENTRIES:
        assert S.estimand_interval_floor(*key,longitudinal=False)==(n,S.FEW_CLUSTER_ESTIMAND_STATUS,None)
print("281 frozen entries, 60 direct model marks, 9 point marks, all other point readings PASS")

def table():
    point.test_the_package_tables_are_the_largest_reading()
def check():
    with pytest.MonkeyPatch.context() as m:
        longitudinal.test_final_floor_inheritance(m)
def reject(label,fn,*args):
    try:fn(*args)
    except AssertionError: print('FAIL as required',label)
    else:raise AssertionError('mutation survived '+label)
check()
table()
k=next(iter(S._UNMEASURED_POINT_ENTRIES))
static=next(x for x in S._MEASURED_POINT_FLOORS if x[1]=='known_regime_mean')
extra=next(x for x,n in S._MEASURED_POINT_FLOORS.items() if n<40 and x not in S._UNMEASURED_POINT_ENTRIES)
for label,attr,key,value in [('missing default','POINT_ESTIMAND_FLOORS',k,S._MEASURED_POINT_FLOORS[k]),('extra default','POINT_ESTIMAND_FLOORS',extra,40),('changed measurement','_MEASURED_POINT_FLOORS',k,40),('changed static','POINT_ESTIMAND_FLOORS',static,41)]:
    with patch.object(S,attr,dict(getattr(S,attr))|{key:value}):reject(label,table)
def mutate(fn,old,new,label):
    source=inspect.getsource(fn)
    assert source.count(old)==1,old
    ns=dict(vars(S))
    exec('from __future__ import annotations\n'+source.replace(old,new),ns)
    with patch.object(S,fn.__name__,ns[fn.__name__]):reject(label,check)
mutate(S._model_floor,'if kind == "msm_identity":','if False:','raw maximum')
mutate(S._model_floor,'max(entries[entry] or 0, floor)','floor','last write model')
mutate(S._direct_floors,'max(entries[key], raised)','raised','last write direct')
mutate(S._model_floor,'if PanelDesign(*design) == IN_SAMPLE_LTMLE_DESIGN:', 'if False:', 'identity only')
mutate(S._model_floor,'in unmeasured','in ()','partial accepted')
mutate(S._model_floor,'in unmeasured','in _longitudinal_floors.UNMEASURED_ENTRIES','retain provisional')
mutate(S._model_floor,'entries[entry] = max(entries[entry] or 0, floor)','if entry!="arm_mean_always_never": entries[entry] = max(entries[entry] or 0, floor)','drop static')
check()
table()
# Reuse the review's synthetic moment generator, never a pilot or a study.
gate=(row/'evidence-review/close/gate.py').read_text()
ns={}
with patch.object(L,'ENTRY_RAISES',L.ENTRY_RAISES):
    exec(gate,ns)
def licensed(drop):
    fm=ns['fm']
    ratio=fm.paired_ratio(ns['moments'](400,[1.2]+[.699]*399,drop),.95).ratio
    frame=ns['cells'].copy()
    frame.loc[0,'paired_ratio']=ratio
    licensed=bool(ns['pilot'].licensing_table(frame).licensed.iloc[0])
    decisions=[ns['seq'].decide(ns['moments'](n,.85),look=n,lost=0,licensed=licensed).decision for n in ns['seq'].LOOKS]
    assert decisions==(['open','open','open','fail','fail'] if drop else ['pass']*5)
    return licensed
def pair(read):
    assert [read(False),read(True)]==[False,True]
pair(licensed)
reject('property only',pair,lambda drop:licensed(False))
reject('truncated pilot',pair,lambda drop:licensed(True))
# The review's five-term counterexample with the first panel, under each floor input.
H='ltmle_in_sample'
d=law.DESIGNS_BY_NAME['k1_l2_censored_end']
fixture=(row/'evidence-review/close/audit.py').read_text()
exec(fixture[fixture.index('def draw('):fixture.index('s=next(')])
exec(fixture[fixture.index('def design('):fixture.index('S.LONGITUDINAL_ESTIMAND_FLOORS=dict(F)')])
x=draw(d,15,0)
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    for marks in ({(H,d.package,'rule_mean'),(H,law.DESIGNS_BY_NAME['k2_l2_none_survival'].package,'rule_mean')},frozen):
        with patch.object(S,'UNMEASURED_LONGITUDINAL_ENTRIES',marks|{(H,d.package,'msm_identity')}):
            fits=[D.subject(d,15,H,'estimated',exclude=only,reference=None,msm=m).fit(x,id=law.ID,**law.columns(d)) for m in (None,msm)]
            a,b=fits[0].estimates['ey_regimen[rule]'],fits[1].estimates['msm_regimen[r]']
            assert abs(a.psi-b.psi)<1e-10 and abs(a.psi-.5647598)<1e-7 and a.inference==b.inference==S.UNMEASURED_ESTIMAND_STATUS
            print("paired fixture",len(marks),a.inference,b.inference)
print('PASS')
