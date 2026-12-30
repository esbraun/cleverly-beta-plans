"""Export compact UTF-8 logs from tmp. Run from the parent of the three worktrees."""
import re,hashlib,subprocess,sys
from pathlib import Path
out=Path(__file__).resolve().parent
def write(name,s):
 for prefix in [str(Path.cwd()),Path.cwd().as_posix()]:
  s=s.replace(prefix+'\\','').replace(prefix+'/','')
 assert not re.search(r'(?i)\b[a-z]:[\\/]',s),name
 s=s.replace('\r','').rstrip()+'\n'
 assert len(s.encode())<1000000
 (out/(name+'.txt')).write_text(s,encoding='utf8',newline='\n')
def read(key):return Path('tmp',key+'.log').read_text(encoding='utf8')
for name in ('separate','guards4','weighted','controls','mutfinal','fixedbitsbase','fixedbitstmle','fields','labels','worker0','worker1','gates','finalcomp','witnessbase','finalwitness','trial_sweep','quality2','docschecked','finalfits','comparebase'):
 write(name,read(name))
write('zero',read('zero').split('tmle\\src')[0]+read('zero2'))
checks=['four','frozen','unitstmle','static2','near','base2','fix','cond','ledger']
write('tests','\n\n'.join(name+'\n'+'\n'.join(line for line in read(name).splitlines() if line.startswith(('FAILED ','ERROR ','tmle\\','base\\','scratch\\')) or re.match(r'^\d+ (passed|failed)',line)) for name in checks))
write('docs-build','\n'.join(x for x in read('nox2').splitlines() if x.startswith(('nox >','tmle\\')) or 'myst_nb' in x))
def test_failures(key):return {line[7:].split('@')[0] for line in read(key).splitlines() if line.startswith('FAILED ')}
failed=test_failures('static2')|test_failures('near')
base=test_failures('base2')
assert len(failed)==31 and len(base)==26 and base<=failed
assert not any(test_failures(k) for k in ('fix','cond','ledger'))
def hashes(name):return [l for l in read(name).splitlines() if re.search(' [0-9a-f]{64}$',l)]
assert len(hashes('fixedbitsbase'))==34 and hashes('fixedbitsbase')==hashes('fixedbitstmle')
assert read('initial-gates')==read('gates') and read('comp')==read('finalcomp')
assert read('mutfinal').count('TESTS_FAILED')==31 and read('separate').count('TESTS_FAILED')==1
assert 'changed verdicts 0' in read('gates')
assert 'Traceback' not in read('finalwitness')
assert 'differs from trial' not in read('trial_sweep')
assert "'compared': 5000" in read('trial_sweep')
lines=['34 equal hashes','32 failed mutations','5 failures unique to build, repaired and rerun',*sorted(failed-base),'26 also failed on BASE','Replay and rank report unchanged by the cluster repair']
for d in ['tests/unit','docs','src','tests/canonical/recorded-before.md']:
 for f in subprocess.check_output(['git','-C','tmle','diff','--name-only','--',d],text=True).splitlines():
  data=Path('tmle',f).read_bytes()
  assert b'\r' not in data,f
  lines.append(hashlib.sha256(data).hexdigest()+' '+f)
write('summary','\n'.join(lines))
for f in out.iterdir():
 assert f.stat().st_size<1000000 and b'\r' not in f.read_bytes(),f.name
print('All evidence checks passed')
