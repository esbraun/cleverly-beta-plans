"""Collect portable test IDs, run summaries and paths of absent study inputs."""
from pathlib import Path
import re,json
d=Path(__file__).resolve().parent
root=d.parents[4]
out={}
def path_id(line):
    for tree in ('tmle','base','tmp'):
        line=line.replace(str(root/tree),tree)
    return line.replace(str(root),"workspace").replace('\\','/')
for log in ['static8base','test8tmlestatic','test8tmlenew','test8basedirect','test8tmledirect','test8baseroutes','test8tmleroutes','test8baseindirect','test8tmleindirect','test8baseretry','test8tmleretry','mypy89base','mypy89tmle','ruff89base','finalruff8']:
    p=root/'tmp'/(log+'.log')
    if not p.is_file():continue
    text=p.read_text(encoding='utf8',errors='replace')
    last=text.strip().splitlines()[-1:] or ["pending"]
    print(log,last[0][:120])
    ids=sorted(path_id(l.split(' - ',1)[0]) for l in text.splitlines() if l.startswith(('FAILED tests','ERROR tests')))
    out[log]=ids
    files=sorted(set(re.findall(r"tests/canonical/[\w./-]+\.(?:csv(?:\.gz)?|jsonl?(?:\.gz)?|parquet|npz|gz|txt)",path_id(text).replace("//","/"))))
    record=[path_id(last[0]),*ids,"study paths",*files]
    s='\n'.join(record)+'\n'
    if len(s.encode())<980000 and "pending" not in last:(d/(log+'.txt')).write_text(s,encoding='utf8',newline='\n')
for pair in [('static8base','test8tmlestatic'),('test8basedirect','test8tmledirect'),('test8baseroutes','test8tmleroutes'),('test8baseindirect','test8tmleindirect'),('test8baseretry','test8tmleretry')]:
    a,b=pair
    if a not in out or b not in out:continue
    for i,j in [(a,b),(b,a)]:
        diff=sorted(set(out[i]).difference(out[j]))
        print(i,'only',len(diff))
        for key in diff:print(key)
