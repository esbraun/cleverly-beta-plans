"""Reconstruct estimand arithmetic and inspect the negative controls. No Monte Carlo."""
import csv,json,random,re,sys
from pathlib import Path
random.seed(417)
base=Path(__file__).resolve().parents[2]
src=Path(sys.argv[1])
studies=dict(json.loads(l) for l in (base/'runs/D/grid_studies.jsonl').read_text(encoding="utf8").splitlines())
cases=['canonical-tmle','canonical-cvtmle','canonical-ltmle','canonical-ltmle-survival','canonical-ltmle-competing','clustered-tmle','weighted-tmle','point-treatment-survival','canonical-drtmle']
for slug in cases:
    study=studies[slug]
    root=src/study['folder']
    def read(file):
        with (root/file).open(encoding="utf-8-sig") as fh:return list(csv.DictReader(fh))
    rows=read("summary.csv")
    cells=read("properties.csv")
    scenarios={}
    for row in rows:
        name=row["estimand"]
        group=row["implementation"],row["scenario"]
        if 'cleverly' not in group[0].lower() and 'python' not in group[0].lower():continue
        scenarios.setdefault(group,{})[name]=float(row["truth"])
    tested=0
    for group,tr in scenarios.items():
        for name,x in tr.items():
            if name in ('ate','rr','or') and {'ey1','ey0'}<=tr.keys():
                a,b=tr['ey1'],tr['ey0']
                want={'ate':a-b,'rr':a/b,'or':a*(1-b)/(b*(1-a))}[name]
            elif name.startswith('ate_regimen['):
                a,b=name.split('[',1)[1][:-1].split(' vs ')
                b,tail=re.match(r'([^,@]+?)(,.*| @.*|)$',b).groups()
                arm=next((kind for kind in ('ey_regimen','risk_regimen','cif_regimen')
                          if f'{kind}[{a}{tail}]' in tr),None)
                if not arm or f'{arm}[{b}{tail}]' not in tr:continue
                want=tr[f'{arm}[{a}{tail}]']-tr[f'{arm}[{b}{tail}]']
            else:continue
            if abs(want-x)>1e-9: print('unexpected',slug,group,name,want,x)
            if abs(want)>1e-6:
                assert abs(-want-x)>1e-9
                tested+=1
    negative=[r for r in cells if r['role']=='control']
    disc=[r for r in negative if r['bias_discriminated']=='True']
    cov=[r for r in negative if r['coverage_ci_upper'] and float(r['coverage_ci_upper'])<.90]
    ratios=[abs(float(r['bias_margin'])/float(r['truth'])) for r in cells
            if r['role']=='positive' and r['bias_margin'] and r['truth'] and abs(float(r['truth']))>1e-8]
    print(slug, 'expected: nonzero identities, opposite signs detected. observed:',tested,
          'groups',len(scenarios),'implementations',sorted(set(r['implementation'] for r in rows)),
          'controls',len(negative),'discriminated',len(disc),'upper <.90',len(cov),
          'largest bias margin / |nonzero truth|',max(ratios,default=None))
