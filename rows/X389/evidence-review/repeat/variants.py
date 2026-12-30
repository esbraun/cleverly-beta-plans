from pathlib import Path
root=Path('plans/rows/X389/evidence-review/change')
def run(name,*changes):
 print(name)
 s=(root/(name+'.py')).read_text()
 for a,b in changes:
  assert a in s
  s=s.replace(a,b)
 exec(s,{})
load=('    d=r.repeats','    from cleverly.estimators.serialize import loads,dumps\n    r=loads(dumps(r))\n    d=r.repeats')
run('missing',('.25','.4'),('Incremental(2.)','Incremental(.7)'))
run('vector',('causes={1:"x",2:"y"},',''),('e=r.integers(1,3,200)','e=np.ones(200,int)'),('{2:2.}','{1:.7}'))
run('held',('causes={1:"x",2:"y"},',''),('e=r.integers(1,3,200)','e=np.ones(200,int)'),('    e=c.','    try: e=c.'),('    try: names','    except Exception as x: print(bool(k),type(x).__name__,x.refusal.reason);continue\n    try: names'))
run('docs',('[(2,),None]','[(1,), (1,2)]'),('    try: print(h','    from cleverly.estimators.serialize import loads,dumps\n    r=loads(dumps(r))\n    try: print(h'))
run('loss',load,('57.5','58.0'))
run('dangling',load,('57.5','58.0'),('**opts)','repeats=2,**opts)'))

