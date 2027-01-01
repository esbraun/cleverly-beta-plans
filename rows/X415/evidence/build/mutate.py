"""Run from the work folder, with tmle/src and tmle on the import path."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

module = Path("tmle/tests/unit/test_estimator_invariances.py")
scratch = Path(tempfile.mkdtemp(dir="."))
standalone=scratch/module.name
shutil.copyfile(module,standalone)
def run(label, target, count, env=None, expected=None):
    cmd = [sys.executable, "-m", "pytest", "-q", "--tb=short", "-rf", str(target)]
    p = subprocess.run(cmd, env=env, capture_output=True, text=True)
    log = p.stdout+p.stderr
    (scratch/(label+".log")).write_text(log)
    print(label)
    for line in log.splitlines():
        if line.startswith(("FAILED ", "E   ", "[XPASS(strict)]")):
            print(line.replace(str(scratch), "scratch")[:260])
    print(log.splitlines()[-1])
    assert p.returncode==1 and f"{count} failed" in log
    if expected: assert expected in log
    return log

for row,path,line,old,new,item,expected in [
    ("X382","longitudinal/sequential",5510,"np.count_nonzero(w > 0.0) / n","1.0","test_X382_deletion","AssertionError"),
    ("X388","msm",256,"if np.all(np.isfinite(gram)) and np.all(diagonal > 0):","if False:","test_X388_term","_UnidentifiedProjectionError"),
    ("X356","estimators/reduced",676,"terms, transform = orthonormal_terms(terms, data.weights)","p = terms.shape[1]; transform = (np.eye(p), np.ones(p), np.arange(p))","test_X356_basis","AssertionError"),
]:
    src=scratch/row/"src"
    shutil.copytree("tmle/src",src)
    file=src/"cleverly"/(path+".py")
    original=file.read_text()
    lines=original.splitlines(keepends=True)
    assert old in lines[line-1]
    lines[line-1]=lines[line-1].replace(old,new)
    file.write_text("".join(lines))
    try:
        run(row,str(standalone)+"::"+item,2 if row=="X382" else 1,
            dict(os.environ,PYTHONPATH=str(src.resolve())+os.pathsep+str(Path("tmle").resolve())),expected)
    finally:
        file.write_text(original)

control=scratch/"test_controls.py"
control.write_text('''
from tests.unit import test_estimator_invariances as m
import pytest
from types import SimpleNamespace

def test_remove_iptw(monkeypatch):
    monkeypatch.setattr(m,"ROUTES",tuple(r for r in m.ROUTES if r.name!="iptw"))
    m.test_coverage()

def test_new_method(monkeypatch):
    new=m.universe()|{"method:phantom"}
    monkeypatch.setattr(m,"universe",lambda:new)
    m.test_coverage()

def test_limit():
    rows=m.compare("ordinary","S",*m.pair("ordinary","S"))
    x=next(x for x in rows if len(x.actual)==4)
    x.actual[3]=x.expected[3]+2*x.allowance[3]
    m.finish("ordinary","S",rows)

def test_warning(monkeypatch):
    original=m.fit
    def drop(*args):
        obj,w,v=original(*args)
        if drop.second:
            k=next(iter(w))
            w[k]-=1
        drop.second=True
        return obj,w,v
    drop.second=False
    monkeypatch.setattr(m,"fit",drop)
    m.pair("ordinary","S")

def test_status():
    a,b,_=m.pair("ordinary","S")
    m.compare_result(a,SimpleNamespace(status="flipped",fit_warnings=b.fit_warnings))

@pytest.mark.parametrize("n,ch",[m.case(n,c,n,c) for n,c in m.ISSUES])
@pytest.mark.parametrize("mode",["equal","error"])
def test_strict(n,ch,mode,monkeypatch):
    finish=m.finish
    def change(name,code,checks):
        if mode=="error":raise RuntimeError("unrelated")
        for row in checks:row.actual=row.expected.copy()
        finish(name,code,checks)
    monkeypatch.setattr(m,"finish",change)
    if n=="node":m.test_node_shuffle("X410")
    else:m.test_invariance(n,ch)
''')
log=run("controls",control,15)
assert log.count("[XPASS(strict)]")>=5
assert log.count("RuntimeError: unrelated")>=5
assert not any(k in log for k in ("StopIteration","AttributeError","IndexError"))
print("All 18 mutations detected. Source copies restored.")
