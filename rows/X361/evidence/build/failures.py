from pathlib import Path
import re,sys
root=Path(__file__).resolve().parent
for tag in sys.argv[1:]:
 lines=(Path('../scratch')/(tag+'.log')).read_text(encoding='utf8').splitlines()
 cases=[re.sub('@[a-z_0-9]+]?$','',line.split(' ',1)[1].split(' - ')[0]) for line in lines if line.startswith(('FAILED tests/','ERROR tests/'))]
 (root/(tag+'.txt')).write_text('\n'.join([*sorted(cases),lines[-1]])+'\n',newline='\n')
 print(tag,len(cases),lines[-1])
