from pathlib import Path
import re
def resolve(path, choices):
    file=Path('tmle')/path
    it=iter(choices)
    text=re.sub(r'^<<<<<<< HEAD\n(.*?)^=======\n(.*?)^>>>>>>> .*?\n',lambda m: next(it)(*m.groups()),file.read_text(),flags=re.S|re.M)
    assert next(it,None) is None
    file.write_text(text)
both=lambda a,b:a+b
incoming=lambda a,b:b
root='src/cleverly/inference/'
resolve(root+'_hidden.py',[
 lambda a,b:a.splitlines(True)[0]+b,
 lambda a,b:a.split('    linear =')[0].replace('if ratio:', 'if ratio and fraction:')+b,
 incoming,
 lambda a,b:b.replace('return float(bound)','return _cluster_bound(float(bound)) if grouped is not None else float(bound)')])
p=Path('tmle')/root/'_hidden.py'
p.write_text(p.read_text().replace('_ratio_reach(*args, B, O, alpha)', '_ratio_reach(*args, B, O, alpha, **noise_options)'))
resolve(root+'influence.py',[
 lambda a,b:a.split('\n',1)[1],
 lambda a,b:a.replace('bound, _ =','bound ='),
 lambda a,b:'        grouped ='+a.split('        grouped =')[1].replace('exact=exact, ',''),
 lambda a,b:a.split('\n',1)[1]])
resolve(root+'results.py',[both,incoming,both,lambda a,b:''.join(line for line in a.splitlines(True) if 'exact=' not in line)])
p=Path('tmle')/root/'results.py'
p.write_text(p.read_text().replace('bound, exact = observed_variance(', 'bound = observed_variance('))
for name in ['evidence','inference']:
    resolve('docs/technical-reference/'+name+'.md',[lambda a,b:b.replace('At nonzero','For eligible independent rows at nonzero')+'\n'+a])
p=Path('tmle/tests/unit/test_cluster_attributable.py')
p.write_text(p.read_text().replace('grouped=(ids, None))[0]', 'grouped=(ids, None), fraction=False)'))
