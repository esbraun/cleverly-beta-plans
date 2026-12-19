"""Read named defaults without instantiating estimators or compiling package bytecode."""
import ast
import csv
import sys
from pathlib import Path

root = Path(sys.argv[1])
src = root/'src/cleverly'
out = Path(__file__).resolve().parents[2]/'runs/D'
files = ('estimators/tmle.py','estimators/ctmle.py','estimators/drtmle.py','estimators/iptw.py',
         'longitudinal/estimator.py','longitudinal/structural.py','longitudinal/blip.py',
         'longitudinal/collaborative.py','longitudinal/drift.py','riesz/engine.py','methods.py')
classes = set('TMLE CTMLE DRTMLE AdaptiveIPTW LTMLE SDR IPSI _SequentialEstimator _Baseline ParametricGFormula StructuralNestedMean BlipProjection SurvivalCTMLE SurvivalDRTMLE RieszTMLE CrossFitting Inference ModelSpec Targeting Runtime TMLEMethod CollaborativeTMLEMethod DRTMLEMethod AdaptiveIPTWMethod SDRMethod IPSIMethod ParametricGFormulaMethod GComputationMethod IPWMethod RieszTMLEMethod'.split())
defaults={}
for file in files:
    for node in ast.parse((src/file).read_text(encoding='utf8')).body:
        if not isinstance(node,ast.ClassDef) or node.name not in classes:
            continue
        fields={}
        for child in node.body:
            if isinstance(child,ast.AnnAssign) and child.value is not None:
                fields[ast.unparse(child.target)] = (ast.unparse(child.value),child.lineno)
            if isinstance(child,ast.FunctionDef) and child.name=='__init__':
                a=child.args
                fields.update((k.arg,(ast.unparse(v),k.lineno))
                    for k,v in list(zip(reversed(a.args),reversed(a.defaults)))+list(zip(a.kwonlyargs,a.kw_defaults)) if v is not None)
        defaults[node.name] = (file, fields)
with (out/'grid_defaults.csv').open('w',encoding='utf8',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['class','option','default expression','source'])
    for name,(file,fields) in defaults.items():
        for k,(value,line) in fields.items():
            if not k.startswith("_"): writer.writerow([name,k,value,f'src/cleverly/{file}:{line}'])
print('Classes with explicit defaults', {k:len(v[1]) for k,v in defaults.items()})
print('Names', sorted({k for _,fields in defaults.values() for k in fields}))
