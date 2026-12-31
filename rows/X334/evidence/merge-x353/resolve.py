from pathlib import Path
import re,os
def fix(m):
 a,b=m.groups()
 if 'pieces = _node_scores' in a:
  return a.replace('        del state', b.splitlines()[0]+'\n        del state').replace('columns, pieces','columns, cells, pieces').replace('            pieces,','            cells,\n            pieces,')
 if 'def _node_scores' in a:
  return b.splitlines()[0]+'\n'+a+'\n\n'+b[b.index('def _reported_cells'):]
 if 'predictions =' in a:return a[:a.index('                cells =')]+b
 if 'estimate_scopes' in a or 'hidden_variance' in a:return a.splitlines()[0]+'\n'+b
 if '_leveraged' in a:return a+b
 if a.startswith('The recorded study'):return a+'\n'+b.replace('so the\nresult stands.', 'so the floor change\nalone leaves the recorded result standing.')
 x,y=a.splitlines(True),b.splitlines(True)
 if 'few_cluster' in x[0]:return ''.join(y[:2]+x[2:])
 if 'weighted_lmtp' in x[0]:return a+''.join(y[2:])
 assert 'ltmle' in x[1]
 return x[0]+'|'.join(v.rstrip()+u[len(os.path.commonprefix([u,v])):] if u!=v else u for u,v in zip(x[1].split('|'),y[1].split('|'),strict=True))
for f in ['src/cleverly/longitudinal/hazard.py','src/cleverly/estimators/iptw.py','tests/unit/test_longitudinal_mixed_node_sites.py','docs/technical-reference/inference.md','docs/technical-reference/method-evidence/mtp-policy-variance.md','tests/canonical/recorded-before.md']:
 p=Path(f)
 t,n=re.subn('(?ms)^<<<<<<< HEAD\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n',fix,p.read_text(encoding='utf8'))
 assert n
 t=t.replace('held cells of each regimen and horizon (:func:`_reported_cells`).','held cells of each regimen and horizon (:func:`_reported_cells`).  ``residuals`` holds the\n    final score brackets by horizon, shared across plans for a single treatment node.')
 p.write_text(t,encoding='utf8',newline='\n')
 print(f,n)
