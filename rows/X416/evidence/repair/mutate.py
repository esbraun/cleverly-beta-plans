"""Nine wrong versions of the new modules; run from the library root, 2 minutes."""
import subprocess,pathlib,sys
R=pathlib.Path('tests/studies/evidence'); 
M=[('completions ignored','reading.py','for j in range(self.k + 1):','for j in range(0):'),
('lost v never withheld','reading.py','for v in range(self.k - j + 1):','for v in range(1):'),
('observed check dropped','reading.py','        yield binary_pairs(self.n, self.w, self.h, 0, 0, 0)\n','' ),
('forbidden ignores losses','reading.py','self.w + self.k:','self.w:'),
('header not checked','shards.py','if not sep or line != header(identity, implementation, label, cell, replicate, payload):','if not sep:'),
('merge in shard order','shards.py','    for t in plan.tasks:\n        yield (','    for t in sorted(plan.tasks, key=lambda t: t.index):\n        yield ('),
('availability population unchecked','reading.py','and gates[a]["population"] == g["population"]',''),
('exhausted cell allowed','reading.py','        if failed[cell] == n:','        if False:'),
('receipt not compared','shards.py','if closed and canonical(load(receipt)) != canonical(seal):','if False:')]
for name,f,a,b in M:
    p=R/f; s=p.read_text(); assert s.count(a)==1,(name,s.count(a))
    try:
        p.write_text(s.replace(a,b))
        r=subprocess.run(['.venv/bin/pytest','-q','-x','-p','no:cacheprovider','--deselect','tests/unit/test_study_shards.py::test_identity_thin','--deselect','tests/unit/test_study_shards.py::test_identity_rr','tests/unit/test_study_reading.py','tests/unit/test_study_shards.py'],capture_output=True,text=True)
        print(name,'CAUGHT' if r.returncode==1 else 'SURVIVED',[l for l in r.stdout.splitlines() if l.startswith('FAILED')][:1],flush=True)
    finally: p.write_text(s)
