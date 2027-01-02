from pathlib import Path
import re,sys
E=Path('plans/rows/X423/evidence/build-2')
for n in sys.argv[1:]:
 p=Path(n+'.log')
 s=p.read_text()
 rows=[line.rstrip() for line in s.splitlines() if line.startswith(('tests/unit/','FAILED ','ERROR ','SKIPPED ','XFAIL ','E   FileNotFoundError:','red/','collecting ... collected')) or re.search(r'\d+ (passed|failed|skipped|deselected|xfailed|errors?)\b',line)]
 s='\n'.join(rows)+'\n'
 s=s.replace(str(Path.cwd())+'/tmle/','').replace(str(Path.cwd())+'/base/','')
 (E/(n+'.txt')).write_text(s)
