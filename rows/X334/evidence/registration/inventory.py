from pathlib import Path
import json,subprocess
E=Path(__file__).parent
out=subprocess.check_output(['rg','--no-heading','--sort','path','-n','-i','correlated.contrast.interval|hazard.time.varying.multinode|mtp.policy.variance|334102[67]|20261902|20265005|x334','-g','*.py','-g','*.md','-g','*.csv','-g','!tests/canonical/*/*csv','-g','*.yml','-g','*.toml','.']).decode().replace('\\','/')
(E/'inventory.txt').write_text(out,newline='\n',encoding='utf8')
print(len(out),*sorted(set(l.split(':')[0] for l in out.splitlines())),sep='\n')
for k in ['correlated_contrast_interval','hazard_time_varying_multinode','mtp_policy_variance']:
 d=Path('tests/canonical')/k
 j=json.loads((d/'manifest.json').read_text())
 for key,v in j.items():
  if key not in ['configuration','runtime']: print(key,str(v)[:160])
 if k.startswith('cor'):print(j.get('study_module_sha256'))
