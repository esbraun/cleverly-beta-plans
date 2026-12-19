"""Generate the compact six-column audit table from the two inventory snapshots."""
import json
import random
random.seed(712)
from collections import Counter
from pathlib import Path

out = Path(__file__).resolve().parents[2] / 'runs/D'
def load(name):
    return dict(json.loads(line) for line in (out/f'grid_{name}.jsonl').read_text(encoding='utf8').splitlines())

rows = load("rows")
studies = load("studies")
assert len(rows)==459
def brief(values):
    return '/'.join(str(v) for v in values) or '-'

def val(v):
    if isinstance(v,list):
        return brief(val(x) for x in v)
    return str(v)

def ns(st):
    values = {int(float(i['n'])) for i in st["primary"]+st["props"] if i.get('n') and float(i["n"])>0}
    return brief(sorted(values))

profiles = {}
lines = ["| support row | dimensions the label conditions on | grid its study measured | unmeasured dimensions a user can vary | probed? | finding |",
         "| --- | --- | --- | --- | --- | --- |"]
for rid, r in rows.items():
    k = r['key']
    opts = dict(k['options'])
    profile = ', '.join(f'{name}={val(value)}' for name,value in sorted(opts.items()))
    op = profiles.setdefault(profile,1+len(profiles))
    axes = ' · '.join(val(k[a]) for a in ('engine','family','outcome','missing','treatment','weighting','splitting','dependence','qualifiers'))
    axes += f" · O{op} · "+brief(r['kinds'])
    if r['shortfalls']: axes += ' (shortfall '+brief(sorted(set(t for t,_ in r['shortfalls'])))+')'
    if r['stacked_score_learners']: axes += ' score classes pinned'
    if r['kind_families']: axes += ' restricted '+brief(t+'='+brief(f) for t,f in r['kind_families'])
    def ref(s):
        study=studies[s]
        matches=[c for c in study['primary']+study['props'] if any(name in r['cells'] for name in (c.get('scenario'),c.get('cell'),c.get('property'),str(c.get('property'))+'/'+str(c.get('cell'))))]
        hit=ns({'primary': matches,'props':[]})
        return s+' ('+ns(study)+(' · exact '+hit if hit!='-' else '')+')'
    refs = ', '.join(ref(s) for s in r['evidence'])
    cells = ', '.join(r['cells'])
    if len(cells) > 100: cells = f"{len(r['cells'])} cells starting {cells[:65]}…"
    gap = ['W']
    if opts.get('fluctuation')=='logistic': gap.append('L')
    if k['engine'][0]=='collaborative_tmle': gap.append('S')
    if k['kind']=='point' and 'known_mechanism' not in k['qualifiers'] and k['engine'][0] in ('tmle','drtmle'): gap.append('P')
    if 'band' in r['kinds']:
        axes += ' band=' + ','.join(brief(t) for t in r['band_options'])
        axes += ' draws=' + brief(n for _,n in r['band_option_draws'])
    if k['kind']=='point' and 'strata' in k['qualifiers']: gap.append('Z')
    if 'units' not in opts: gap.append('N')
    if any(t in r['kinds'] for t in ('wald','wald_t','wald_policy','band','bootstrap')): gap.append('A')
    if 'in_sample' not in k['splitting'] and 'outer_folds' not in opts: gap.append('F')
    if 'repeated' in k['splitting'] and 'repeats' not in opts: gap.append('R')
    if k['dependence']!='iid': gap.append('C')
    if k['weighting']!='none': gap.append('D')
    if k['missing']!=['complete']: gap.append('M')
    if 'gaussian' in k['outcome']: gap.append('Y')
    if k['kind']=='longitudinal': gap.append('H')
    if any(p in k['family'] for p in ('P5','P6','P7','P8','P9','P10','P11','P12','P13','P14')): gap.append('I')
    if 'bootstrap' in r['kinds'] or 'bootstrap_bca' in r['kinds']: gap.append('B')
    lines.append('| '+' | '.join(str(v).replace('|','&#124;') for v in
        (rid,axes, refs+' · '+cells, ' '.join(gap), 'fit' if rid in ('T01.binary','T02.binary') else 'key', 'D-001' if rid=='T01.binary' else '—'))+' |')
lines.extend(['','### Exact option profiles',''])
for profile, number in profiles.items(): lines.append(f'- O{number} `{profile}`')
(out/'grid_table.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(len(rows), len(profiles),len(studies))
print(*lines[:6],sep='\n')
