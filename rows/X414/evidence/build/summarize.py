from pathlib import Path
import re
out=Path(__file__).parent
for name in ['near','static','floors','finaltests','static2','smoke','types','types2','lint','format','sphinx']:
    path=Path(name+'.log')
    if not path.exists():continue
    lines=path.read_text().splitlines()
    if name=='smoke':keep=lines
    else:keep=[l for l in lines if l.startswith(('FAILED ','SKIPPED '))]+lines[-1:]
    print(name,*keep,sep='\n')
