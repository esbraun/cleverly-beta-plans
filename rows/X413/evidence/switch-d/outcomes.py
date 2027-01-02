"""Compact verification results without machine-specific paths."""
import re
from pathlib import Path
for name in ('static','base','readers','basereaders','sphinx','links','lastlinks','format','ruff','mypy','prose','reviewlinks','reviewpages','reviewruntime','reviewformat','reviewprose','reviewsphinx'):
    log=Path(name+'.log').read_text(errors='replace')
    print(name)
    for l in log.splitlines():
        if re.match(r'^(FAILED |[0-9]+ (?:failed|passed|skipped)|real\s|user\s|sys\s|Success:|All checks|Actual broken|With planned|Heading removed|Fixture restored|Extension error|.*No module named .myst_nb.|.*files? (?:would be|already) formatted|warning: No Python files)',l):
            print(l.split(' - ')[0][:210])
    if name=='prose': print('Advisory output lines:',len(log.splitlines()))
