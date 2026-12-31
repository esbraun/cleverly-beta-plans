"""Run each registered CLI and the real collector using in-memory index tokens."""
import sys,io,runpy,contextlib,json,hashlib
from pathlib import Path
from unittest.mock import patch
import cleverly
from tests.studies import x334_driver as d,x334_gates as g
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
out=[]
def token(spec,i):return [spec.key,i,spec.seed(i)]
def execute(spec,path,ids,smoke,jobs):
 assert not smoke and jobs==1
 assert path==root/slug/str(j)
 assert list(ids)==list(range(j,spec.count,shards))
 files[path/(spec.key+'.jsonl')]=''.join(json.dumps(dict(rep=i,seed=spec.seed(i),data=token(spec,i)))+'\n' for i in ids)
def summarize(groups,failures,record,scenarios):
 assert record is r and failures.empty and list(groups)==list(d.cells(slug))
 for spec,vals in groups.items():
    assert vals==[token(spec,i) for i in range(spec.count)]
 out.append(f'{slug} {shards} shards {len(files)} files {sum(map(len,groups.values()))} ordered keys')
 raise Done
class Done(Exception):pass
root=Path('../scratch/dry-index-only')
assert not root.exists()
for slug,r in d.RECORDS.items():
 if slug!=g.POLICY: continue
 meta=json.loads((r.artifacts/'manifest.json').read_text())
 assert len(meta['generated_with']['shards'])==d.SHARDS[slug]
 assert meta['configuration']['fit_sets']==list(map(vars,d.cells(slug)))
 shards=d.SHARDS[slug]
 files={}
 cli=str(r.artifacts/'regenerate.py')
 def invoke(*args):
    with patch.object(sys,'argv',[cli,str(root),*args]),contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path(cli,run_name='__main__')
 with patch.object(d,'execute',execute),patch.object(g,'summarize',summarize),patch.object(d.manifest,'provenance',lambda:dict(cleverly_worktree_clean=True)),patch.object(d.manifest,'write_lines',lambda p,s:files.update({p:s})),patch.object(Path,'mkdir',lambda *a,**kw:None):
    for j in range(shards):invoke('--shard',str(j))
    op=Path.open
    with patch.object(Path,'open',lambda p,*a,**k:io.StringIO(files[p]) if p in files else op(p,*a,**k)):
        try:invoke('--collect')
        except Done:pass
        else:raise AssertionError
print(*out,sep='\n')
Path(__file__).with_suffix('.txt').write_text('\n'.join(out)+'\n',newline='\n')
