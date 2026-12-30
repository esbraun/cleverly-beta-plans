"""Check evidence and remove machine-specific traceback prefixes."""
from pathlib import Path
import subprocess,re,sys
here=Path(__file__).resolve().parent
root=Path.cwd()
for p in here.glob("*.txt"):
    s=p.read_text(encoding="utf8")
    s=s.replace(repr(str(root))[1:-1]+chr(92)*2,'').replace(str(Path(sys.base_prefix)/'Lib')+chr(92),'stdlib/')
    s=re.sub(r"(?s)'main/\.git' is owned by:.*?safe.directory main","[local ownership details omitted]",s)
    s=s.replace('\\\\','/').replace('tmle\\src\\','tmle/src/').replace('tmle\\tests\\','tmle/tests/')
    p.write_text(s,encoding="utf8",newline='\n')
def read(name):return (here/(name+'.txt')).read_text(encoding='utf8')
assert len(set(re.findall('^([a-z0-9_]+) TESTS_FAILED FAILED tests/unit/test_score_',read('mutations'),re.M)))==32
print('32 distinct mutations detected')
assert 'changed verdicts 0' in read('samplegates')
assert all('guard calls, active [900, 0]' in read('sample'+i) for i in '01')
print('1800 inactive guards, no changed verdict')
assert read('modules').count('E   FileNotFoundError')==13 and read('static').count('E   FileNotFoundError')==2
for group in ('modules','golden'):assert '1.62612535e-09' in read(group)
print('15 missing-file failures, same hazard miss')
def git(*args):
    return subprocess.check_output(['git','-C','tmle',*args],text=True,stderr=subprocess.DEVNULL).strip()
for study in ['continuous_time_longitudinal','drtmle','drtmle_stratified','ep_cate','ltmle','projection_thin_cells','replicate_thin_projections','snmm_clustered_thin','working_model_few_events']:
    files=git('ls-files','-t','--','tests/canonical/'+study).splitlines()
    for f in files:
        if f.startswith('S ') and ('property-replicates' in f if study not in ['ltmle','continuous_time_longitudinal'] else f.endswith(('/replicates.parquet','/longitudinal-rows.csv.gz'))):print(f)
print(git('rev-parse','HEAD','MERGE_HEAD'))
print(git('ls-files','-u','--','src/cleverly/effect_curves.py'))
for f in here.iterdir():
    raw=f.read_bytes()
    assert len(raw)<1000000 and b'\r' not in raw and str(root).encode() not in raw,f.name
print('LF, files under 1 MB')
