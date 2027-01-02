from pathlib import Path
import subprocess,sys
for tag, module, old, new, case in [
    ('order','results','a, b = result.components','a, b = inputs','signed_level_difference'),
    ('guard','results','or p.score_offset != q.score_offset','','older_risks'),
    ('double','influence','"_added", self._hidden','"_added", 2 * self._hidden','signed_level_difference'),
    ('zero','influence','"_added", self._hidden','"_added", 0.0','signed_level_difference'),
]:
    p=Path('src/cleverly/inference',module+'.py')
    s=p.read_text()
    assert s.count(old)==1
    try:
        p.write_text(s.replace(old,new))
        r=subprocess.run([sys.executable,'-m','pytest','-q','--disable-warnings','--tb=short','tests/unit/test_level_bound.py','-k',case],capture_output=True,text=True)
        print(tag,case,r.returncode, r.stdout.splitlines()[-1],flush=True)
        print(*[line[:160] for line in r.stdout.splitlines() if line.startswith(('E   ','FAILED'))][:6],sep='\n',flush=True)
    finally:
        p.write_text(s)
