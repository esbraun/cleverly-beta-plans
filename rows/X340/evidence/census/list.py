import re,json
from pathlib import Path
from tests.studies.evidence.registry import registered
rows=[]
pat=re.compile(r"\bLTMLE\b|\bSDR\b|SurvivalDRTMLE|RieszLTMLE")
S=registered()
for s in S:
    ms=[m for m in s.modules if m.endswith('.py') and 'evidence/' not in m and Path(m).exists() and pat.search(Path(m).read_text())]
    if ms: rows.append(dict(slug=s.slug,art=s.artifacts.name,run=s.runner_module,prop=s.properties_module,pol=s.publication_policy,n=max([s.n,*s.scenario_n.values()]),kind=s.record_kind))
print(len(S),len(rows)); json.dump(rows,open('/tmp/studies.json','w'),indent=0)
for x in rows: print(x['slug'],x['run'].split('.')[-1],x['prop'].split('.')[-1],x['pol'],x['n'],x['kind'])
