from pathlib import Path
import ast,re,subprocess
args=[]
files=subprocess.check_output(["git","diff","--name-only","HEAD","--","tests/unit"],text=True).splitlines()
for f in files:
 if not f.startswith('tests/unit/test_'):continue
 delta=subprocess.check_output(["git","diff","-U0","HEAD","--",f],text=True)
 lines={int(x) for x in re.findall(r'^@@ .*?\+(\d+)',delta,re.M)}
 s=Path(f).read_text()
 for fn in ast.walk(ast.parse(s)):
    if not isinstance(fn,ast.FunctionDef) or not fn.name.startswith('test_'):continue
    if not any(fn.lineno<=n<=fn.end_lineno for n in lines):continue
    if any(x in fn.name for x in ('parallel','worker','_jobs','registered','study_reproduces')):continue
    if re.search(r'395701|935201|3963840[23]|40827031|41263017',s):continue
    for node in ast.walk(ast.parse(s)):
        if isinstance(node,ast.ClassDef) and node.lineno<fn.lineno<node.end_lineno:
            args.append(f+'::'+node.name+'::'+fn.name)
            break
    else:args.append(f+'::'+fn.name)
print(*sorted(set(args),key=lambda x:('few_folds' not in x,'repeats' not in x,'_study' in x,x)),sep='\n')
