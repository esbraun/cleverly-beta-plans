"""Keep relative, compact records of the local test runs."""
from pathlib import Path
import re
out=Path(__file__).parent
def read(name):
    data=Path('tmp',name+'.txt').read_bytes()
    s=data.decode("utf-16" if data.startswith(b'\xff\xfe') else 'utf-8-sig').replace('\r','')
    s=s.replace(str(Path.cwd()).replace('\\','\\\\')+'\\\\','').replace(str(Path.cwd())+'\\','')
    return re.sub(r"\x1b\[[\d;]*m","",s)
for src,dst in [('routes3','exercise'),('reader2','reader'),('cluster3','cluster-tmle'),('clusterbase3','cluster-base')]:
    (out/(dst+'.txt')).write_text(read(src),newline='\n')
lines=[]
for name in 'st1 basest proj1 proj2 design1 joint2 batch1 base2 repair1 finalproj pilotcheck newonce finaltype docsimpact doclog2'.split():
    log=read(name).strip().splitlines()
    last=log[-1]
    print(name,last)
    lines.extend(['',name]+[line for line in log if line.startswith(('FAILED ','SKIPPED ','checked '))]+[last])
(out/'results.txt').write_text('\n'.join(lines)+'\n',newline='\n')
for path in out.glob('*'):
    assert path.stat().st_size<1000000
    if path.is_file():
        data=path.read_bytes()
        if b'\r' in data or b':\\Users' in data: print("inspect",path)
