"""Read the same compact replay on both trees with the exact display edits on BASE."""
from pathlib import Path
import json, sys
from functools import partial
from tests.studies import cautions_replay as r
from cleverly._inference_status import supplies_inference, STATUS_RECORDS
from cleverly.estimators.dose_response import DoseResponseResult
from cleverly._summary import vocabulary
from cleverly._summary._estimates import estimates_table
mode=sys.argv[1]
assert Path(r.cleverly.__file__).resolve().is_relative_to(Path(mode).resolve()/'src')
print(mode,Path(r.cleverly.__file__).relative_to(Path(mode).resolve()))
r.controls()
r.planted_snapshots()
if mode=='base':
 def public(v):
    return 'influence_curve' if isinstance(v,str) and v in STATUS_RECORDS and supplies_inference(v) else v
 digest=r.digest
 def normalize(v):
    if isinstance(v,dict) and 'inference' in v:
        v=dict(v,inference=public(v['inference']))
    if isinstance(v,r.pd.DataFrame) and 'inference' in v:
        v=v.copy()
        v['inference']=v['inference'].map(public)
    return digest(v)
 r.digest=normalize
 before='few outcomes deciding the contrast because the policies share rows'
 after='a small number of outcomes that decide the contrast'
 c=estimates_table.__code__
 assert before in c.co_consts
 estimates_table.__code__=c.replace(co_consts=tuple(after if x==before else x for x in c.co_consts))
 DoseResponseResult.few_rows_pairs=property(lambda self:tuple(cell.name for cell in self.pair_support if min(cell.kish,cell.rows)<60))
 vocabulary.NOTE_TEXTS={**vocabulary.NOTE_TEXTS,'dose_few_rows':'Fewer than 60 effective rows contribute to the dose window for {names}. More observations near the dose can help.'}
 raw=STATUS_RECORDS['truncated_cumulative_plugin']
 object.__setattr__(raw,'plain_reason',raw.plain_reason.replace('0.95 with an omission_reach of at least 0.65)','0.95, with an omission_reach of at least 0.65 or one that cannot be computed)'))
 object.__setattr__(raw,'reason',raw.reason.replace('together with reach at least 0.65 withholds inference.', 'withholds inference when omission_reach is at least 0.65 or cannot be computed.').replace('at least 0.65: the clipped part of the population is large enough to hide an error of that many standard errors.', 'at least 0.65, or cannot be computed: an upper bound clips, or the plan has a modified dose, an odds tilt, trimmed ratios or a policy whose retention is not predicted for each arm. Then the ratio decides alone.'))
if mode=='tmle':
 c=estimates_table.__code__
 note='poor_overlap not checked. No expected count exists.'
 assert note in c.co_consts
 estimates_table.__code__=c.replace(co_consts=tuple('disabled direct note' if x==note else x for x in c.co_consts))
cases=list(r.KINDS)+[f'sample-{i}' for i in range(400)]
if mode=='joined':cases=[f'sample-{i}' for i in [26,137,174,211,248,285,322,359]]
path=Path(mode+'.jsonl')
done=r.read(path)
with path.open('a') as stream:
 for name in cases:
    if name in done:continue
    if name in r.KINDS:
        row=r.KINDS[name]
        case=r.snapshot(row.fit,row.arguments,False)
    else:
        case=r.snapshot(partial(r.random_fit,int(name[7:])),{},False)
    print(json.dumps([name,case]),file=stream,flush=True)
print('completed',len(r.read(path)))
