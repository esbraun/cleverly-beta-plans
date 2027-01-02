from pathlib import Path
import re
def edit(path,*actions):
    f=Path('tmle')/path
    it=iter(actions)
    s=re.sub(r'^<<<<<<< HEAD\n(.*?)^=======\n(.*?)^>>>>>>> .*?\n',lambda m:next(it)(*m.groups()),f.read_text(),flags=re.S|re.M)
    assert next(it,None) is None
    f.write_text(s)
inf='src/cleverly/inference/'
def records(a,b):
    return a.split('            out = _with_arm_components')[0]+'            if (\n'+b.split('            out = _with_arm_components')[0]+'            out = _with_arm_components'+a.split('            out = _with_arm_components')[1]
def mean(a,b):
    return a.splitlines(True)[0]+b.replace('records.get(next(iter(read)))','records.get(code)').replace('out[name] = replace','mean = replace')+a[a.index('            if code'):].replace('_record=mean._record)', '_record=mean._record, _mar=mar)')
def difference(a,b):
    return b+a.split('\n',1)[1].replace('before[name],','replace(before[name], _mar=mar),')
edit('src/cleverly/estimators/tmle.py',records,mean,difference)
edit(inf+'_hidden.py',lambda a,b:a+b)
edit(inf+'results.py',lambda a,b:b.split('    return policy_contrast')[0]+a)
edit(inf+'influence.py',lambda a,b:'        low, high = self._unit * low, self._unit * high\n'+b,lambda a,b:a)
f=Path('tmle')/inf/'influence.py'
f.write_text(f.read_text().replace('square = (z * self._plugin_std_error()) ** 2','square = (z * self._plugin_std_error() / self._unit) ** 2'))
def ledger(a,b):
    lines={r.split('|')[1]:r for r in a.splitlines()}
    for r in b.splitlines():
        key=r.split('|')[1]
        if key not in lines:
            lines[key]=r.replace('|. These','| These')
        elif 'X426' in r:
            cols=lines[key].split('|')
            cols[4]=cols[4].rstrip().rstrip('.')+' and X426 '
            cols[5]=cols[5].rstrip().rstrip('.')+'. X426 can move limits and coverage with missing binary outcomes '
            cols[6]=cols[6].rstrip().rstrip('.')+'. These reporting cells set no coverage floor. '
            lines[key]='|'.join(cols)
    return ''.join(r+'\n' for r in lines.values())
edit('tests/canonical/recorded-before.md',ledger,ledger,ledger)
