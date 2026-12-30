import sys,runpy
from pathlib import Path
p=Path('plans/rows/X381/evidence-review/rev3')
for name in ['common','bounded','omit','cubic','probe']:
 s=(p/(name+'.py')).read_text().replace('scratch/lib','scratch/copy').replace('3880','8130').replace('3910','8160').replace('range(120)','range(50)').replace('2500+i','8130+i')
 if name=='common': s=s.split(' def metrics')[0]
 if name=='cubic': s=s.replace('assert \'too close\' in str(e)',"assert 'too close' in str(e); print('refused',seed)")
 Path('scratch/'+name+'.py').write_text(s,newline='\n')
for args in ['bounded 60 4000','bounded 15 20000 wrong','cubic','omit 30 20000']:
 print(args);sys.argv=args.split()
 g=runpy.run_path('scratch/'+sys.argv[0]+'.py')
 if args=='probe':g['ordinary']()

