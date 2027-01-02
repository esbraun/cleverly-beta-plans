from pathlib import Path
import ast, collections
calls=collections.Counter()
files=list(Path('tests/studies').rglob('*.py'))
for p in sorted(files):
    for x in ast.walk(ast.parse(p.read_text())):
        if not isinstance(x, ast.Call):continue
        name=ast.unparse(x.func).split('.')[-1]
        if name in ('contrast','smooth_contrast','linear_functional','rmst','rmtl','_difference_of_means'):
            calls[name]+=1
            print(p,x.lineno,ast.unparse(x)[:240])
print(len(files),calls)
import re
grid=Path('tests/studies/survival_grid_law.py').read_text()
print(re.search(r'^K\b.*',grid,re.M)[0])
for p in sorted(files):
    for i,line in enumerate(p.read_text().splitlines(),1):
        if re.search(r'restricted_horizons\s*=|^RMST_HORIZON|return float\(values\[0\] - values\[1\]\)',line):print(p,i,line.strip())
