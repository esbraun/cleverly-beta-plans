from pathlib import Path
exec(Path('scratch/mutants.py').read_text().split('for test,args')[0])
for mode in ['old','shared','both']:
 with pytest.MonkeyPatch.context() as p:
  if mode!='shared':edit(p,I,'_gformula_method','if getattr(data, "markov_order", None) is not None:', 'if False:')
  if mode!='old':edit(p,E,'_check_gformula_plans','if data.markov_order is not None:', 'if False:')
  trial(mode,markov)

