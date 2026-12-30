from pathlib import Path
exec(Path('scratch/mutants.py').read_text().split('for test,args')[0])
for k in [False,True]:
 for causes in [None,{1:'relapse',2:'death'}]:
  trial(('held',k,bool(causes)),held,(k,causes))
for tag,test,args,fn,a,b in [
 ('med',med,('score',),'_point_settings','in {"learned_rule", "mediation"}','== "learned_rule"'),
 ('ipsi',restricted,(False,),'_listed_methods','if ipsi:','if False:'),
 ('markov',markov,(),'_gformula_method','if getattr(data, "markov_order", None) is not None:', 'if False:'),
 ('known',known,(),'_tilts_declared','if not data.is_held_node(time)','')]:
 trial(tag+' control',test,args)
 trial(tag,test,args,(S if tag=='known' else I,fn,a,b))

