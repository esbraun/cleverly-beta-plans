"""From the common parent, create the reference once, then verify its SHA-256 inventory."""
from pathlib import Path
import shutil,hashlib,subprocess
folder=Path(__file__).resolve().parent
trial=Path('scratch/trial')
patch=folder.parents[1]/'probes/fourth/prototype.patch'
if not trial.exists():
 for name in ['src','tests/unit']:
  shutil.copytree(Path('base')/name,trial/name)
 subprocess.run(['patch','-p1','--batch','-i',str(patch)],cwd=trial,check=True)
result=''.join(f'{hashlib.sha256((trial/line[6:]).read_bytes()).hexdigest()} {line[6:]}\n' for line in patch.read_text().splitlines() if line.startswith('+++ b/'))
source=folder/'frozen.txt'
if not source.exists():source.write_text(result,newline='\n')
assert source.read_text()==result
print('Same frozen inventory',len(result.splitlines()))
