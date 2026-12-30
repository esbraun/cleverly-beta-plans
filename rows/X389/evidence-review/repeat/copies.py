from pathlib import Path
exec(Path('scratch/mutants.py').read_text().split('for test,args')[0])
from dataclasses import replace
old='part.name, part.support.label, part.support.evidence'
original=E._fitted_replay_matches
for key in ['part.name','part.support.label']:
 for h in [None,(2,)]:
  trial(key+str(h),hidden,('RegimeMean',h),(E,'_fitted_replay_matches',old,old.replace(key,'None')))
 def witness(r,d,a):
  for name,x in a.estimates.items():
   if x.components:
    first,second=x.components
    alt=replace(first,name='incorrect') if key=='part.name' else replace(first,support=replace(first.support,label='supported' if first.support.label=='experimental' else 'experimental'))
    bad=replace(a,estimates={**a.estimates,name:replace(x,components=(alt,second))})
    print(key,'original accepts',original(r,d,bad),'mutant accepts',fn(r,d,bad))
    break
  return fn(r,d,a)
 with pytest.MonkeyPatch.context() as p:
  edit(p,E,'_fitted_replay_matches',old,old.replace(key,'None'))
  fn=E._fitted_replay_matches
  p.setattr(E,'_fitted_replay_matches',witness)
  hidden('RegimeContrast',None,p)
  print('test passed')

