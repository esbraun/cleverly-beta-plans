import json,re
from pathlib import Path
pat=re.compile(r'arm \d+ among arm|this note appears|Merge rare levels|relative standard deviation of the variance is|event share at this time|No expected count exists|No retention by level|the smaller arm has|Read the support label|read-the-support-label|few_events|caution_counts|9\.2%|24\.4%|few nearby rows|check_interval\(|effective rows decide|dose_few_rows|with so few|so unlikely to|adjusted p-values:|could not be checked for|weighted by w /|its support label names|fewer than .*effective rows|Read the caution for this interval',re.I)
files=list(Path('docs').rglob('*.ipynb'))
print(len(files),'notebooks')
for f in sorted(files):
 if '_build' in f.parts:continue
 for i,cell in enumerate(json.loads(f.read_text())['cells']):
  if cell['cell_type']=='markdown':
   for line in ''.join(cell['source']).splitlines():
    if pat.search(line):print(f,i,cell.get('id',''),line)
