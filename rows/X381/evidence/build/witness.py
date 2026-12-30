"""Use checked-in witness laws and draws. Adapt the instrumentation to the final private interface."""
import cleverly,sys,os,types,runpy
from pathlib import Path
assert Path(cleverly.__file__).resolve().is_relative_to(Path('src').resolve())
base=Path.cwd().name=='base'
os.chdir('..')
folder=Path('plans/rows/X381/evidence-review')
def run(rev,stem,*args):
 print(rev,stem,*args,flush=True)
 path=folder/rev/(stem+'.py')
 sys.argv=[stem,*args]+(['today'] if base else [])
 def read(name):return (path.parent/(name+'.py')).read_text()
 c=types.ModuleType('common')
 sys.modules['common']=c
 s=read('common').split(' def metrics')[0].replace(' orig=ec._pair_holds',' orig=ec._pair_lost')
 exec(s,c.__dict__)
 code=read(stem).replace('error(lost - mean)','error(centred)')
 if rev=='rev3':
  code=code.replace('_pair_holds','_pair_lost')
  code=code.replace('c.met=metrics(*a)','c.met=orig(*a)').replace('return (c.met[1]<=1 if split else True) if mutant else orig(*a)','return (0.,0.) if mutant else c.met')
  code=code.replace('lambda *a: True','lambda *a: (0.,0.)').replace('ec._pair_lost=observe','ec._pair_lost=orig')
  # Rev 4 reports tau instead of the old equation. Disable both limits only in the mutation.
  code=code.replace("m.setattr(ec,'_PAIR_OUTSIDE_BOUND',.01 if split else np.inf)","")
 if stem=='check':
  code=code.replace("runpy.run_path('scratch/probe.py',init_globals={'observe':ec._pair_holds})['ordinary']()","exec("+repr(read('probe').split('if __name__')[0].replace('if not BASE: ec._pair_holds=observe',''))+",globals());ordinary()")
 if stem=='selected':code=code.replace('scratch/rare.py',str(path.parent/'rare.py').replace(chr(92),'/'))
 try:exec(compile(code,str(path),'exec'),{'__name__':'__main__'})
 finally:
  if not base:
   c.ec._target_scores=c.solve
   c.ec._pair_lost=c.orig
  sys.modules.pop('attack',None)
run('rev3','witness')
if base: run('rev4','selected')
else:
 for cmd in ['bounded 60 4000','bounded 15 20000 wrong','cubic','omit 30 20000','check','omit_terms','laws','audit','replay','rare','selected']:
  run('rev4',*cmd.split())
