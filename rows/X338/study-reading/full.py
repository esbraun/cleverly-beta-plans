from tests.unit import test_msm_cumulative_bound_design as t
from pathlib import Path
import tempfile,pytest
import pandas as pd,numpy as np
from scipy.stats import binom,betabinom
from unittest.mock import patch
from collections import Counter
s,p,l,r=t.study,t.pilot,t.law,t.properties
for lost in [None,7]:
 with pytest.MonkeyPatch.context() as m:
  t.test_one_lost_draw_turns_every_gated_cell_of_its_stream_red(m,Path(tempfile.mkdtemp(dir='tmp')),lost)
  print('property accounting test passed lost=',lost)
for fn in [t.test_the_study_and_its_pilot_pass_when_the_claims_hold,t.test_the_critical_counts_are_the_smallest_at_half_a_percent,t.test_a_label_that_no_draw_held_is_unassessed,t.test_the_ordinary_stop_counts_the_losses_that_no_plan_shares,t.test_a_gate_reads_the_first_draws_and_refuses_a_contradiction,t.test_the_record_lists_every_module_the_run_imports]:
 fn()
 print(fn.__name__,'passed')
def group(k):
 d=t.GOOD[t._kind(k)].copy()
 if k=='E2':d.update(caught=.39,hit=.9438,reference=.947)
 if k in t.MISS:d.update(reference=t.REFERENCE[k],hit_caught=1-t.MISS[k])
 elif k in t.SHOWN and k not in t.REFERENCE and k!='O':d.update(reference=t.SHOWN[k])
 x=t._rows(k,s.draws(k,1),1,**d)
 return x[['stream','replicate','phase','arm','eligible','status','ratio','reach','shown','covered','psi','truth','se','terms']]
z=pd.concat((group(k) for k in p.STREAMS),ignore_index=True)
def check(note):
 d=p.decisions(z)
 print(note,d.iloc[-1].to_dict())
check('full good')
z['replicate']+=50
check('shifted')
z['replicate']-=50
z.loc[z.stream=='S1','covered']=np.nan
check('NaN')
z.loc[z.stream=='S1','covered']=0
check('actual zeros')
del z
print('digest excludes changed test',not any('test_silent_outcome_routes' in m for m in p.STUDY.modules+p._OWN))
print('reserved 8,20,28',118*1.3/8,118*1.3/20,211.85*1.3/28)
print('hours 4/3',118*1.3/8/4,118*1.3/8/3)
print('20-way counts',Counter(len(p.blocks(p.STREAMS,(i,20))) for i in range(1,21)))
print('E2 28-way max hours',1072*1.77/3600)
print('all gates alt',len([g for k in l.STREAMS for g in s.gates(k)]))
for rate in [.999,.9995,.9998]:
 print('if remaining all shown, coverage .95, n=6000',rate, sum(binom.pmf(n,6000,1-rate)*binom.cdf(int(np.ceil(n*.9))-1,n,.95) for n in range(1,100)))
