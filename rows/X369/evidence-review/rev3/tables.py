import runpy,sys
from pathlib import Path
sys.stdout=open('scratch/tables.txt','w',newline='\n')
for name in ['cv3','projection']:
 runpy.run_path('plans/rows/X369/evidence-review/repeat/'+name+'.py')
