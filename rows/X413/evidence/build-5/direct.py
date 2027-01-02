"""Check the added Riesz sentence, then compare every other renderer byte."""
from tests.studies import cautions_replay as r
from cleverly._summary._estimates import estimates_table
from pathlib import Path
old=r.read(Path('tmle.jsonl'))
note='poor_overlap not checked. No expected count exists.'
code=estimates_table.__code__
assert note in code.co_consts
for k in old:
 if not k.startswith('riesz:direct-') or k in ('riesz:direct-regimen-dynamic','riesz:direct-contrast'): continue
 spec=r.KINDS[k]
 result=r.capture(spec.fit)
 if isinstance(result,list):
  assert r.snapshot(spec.fit,spec.arguments,False)==old[k]
  continue
 summary=' '.join(str(result.summary()).split())
 print(k,summary.count(note))
 assert summary.count(note)<=1
 if k=='riesz:direct-ate': assert summary.count(note)==1
 try:
  estimates_table.__code__=code.replace(co_consts=tuple('disabled direct note' if v==note else v for v in code.co_consts))
  got=r.snapshot(spec.fit,spec.arguments,False)
  assert got==old[k],(k,r.difference(got,old[k]))
 finally: estimates_table.__code__=code
