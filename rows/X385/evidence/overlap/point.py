"""Distinguish post-fit recalculation from reusing a matched stored pair."""
from pathlib import Path
root=Path(__file__).parent
src=(root/'later.py').read_text().split('import sys')[0]
exec(src.replace('    same=','    print(route,i,names,[(q.inference,q.psi,q.std_error if q.supplies_inference else None,q.interval_scale,q._added,q.stamped_df) for q in (e,late)])\n    same='))
for r in ['rule','three','shared']:
    for i in [1,30,89]:
        env['draw'](r,1,i)
