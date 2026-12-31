from pathlib import Path
import sys,runpy
for s in ['heavy 4 .5 .3 600 12 one','heavy 4 .5 .3 600 12','weights 3 20 .5 12','study_cells low_correlation 0 20','other_studies']:
    name,*args=s.split()
    f=Path(__file__).resolve().parents[2]/'evidence-review'/'x334-overlap'/(name+'.py')
    sys.argv=[str(f),*args]
    if name=='other_studies':
        exec(f.read_text().replace('n<40','n<1').replace('for c in f.cells(s):','for c in f.cells(s):').replace('flush=True)','flush=True); break'),{})
    else:
        runpy.run_path(str(f))
    import importlib,cleverly.longitudinal.estimator as E
    importlib.reload(E)
    importlib.reload(importlib.import_module('cleverly.estimators.tmle'))
