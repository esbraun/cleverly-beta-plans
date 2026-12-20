#!/bin/bash
# From the audit directory. Only system Python and standard library are used.
set -euo pipefail
exec "${PY:-python3}" -B -u - <<'SMOKE_PY'
import hashlib
import io
import os
from pathlib import Path
import signal
import subprocess
import sys
import tarfile
import tempfile
import time

# No real driver, plans tree access by the worker, git, network or cloud binaries.
BOOT = """
import sys,os
sys.path.insert(0,sys.argv[1])
import R_worker as w
w.git_clean = lambda root: None
w.memory = lambda: 12*1024**2
w.LIVE,w.SEND,w.POLL = .45,1.8,.03
if os.environ["TEST_MODE"]=="stall":
    w.LIVE,w.SEND = 1.5,1.0
sys.exit(w.main(sys.argv[2:]))
"""
FAKE = """
import os,sys,time
from pathlib import Path
def note(s):
    with open("calls","a") as f:
        print(s,file=f)
_,stage,out,cell,*args = sys.argv
where = Path(out)/stage/cell
mode = os.environ["TEST_MODE"]
summary = "--summary" in args
verify = "--verify" in args
a,b = (0,12) if summary else tuple(int(args[args.index(k)+1]) for k in ("--start","--stop"))
op = "summary" if summary else "verify" if verify else "fit"
note(f"{op} {cell} {a} {b}")
print("synthetic stdout",flush=True)
print("synthetic stderr",file=sys.stderr,flush=True)
for i in range(a,b):
    path = where/f"{i:05d}.json.gz"
    expected = f"{cell}-{i}".encode()
    if verify or summary or path.exists():
        if path.read_bytes()!=expected:
            sys.exit(17)
    else:
        with path.open("xb") as f:
            f.write(expected)
        note(f"published {cell} {i}")
if mode in ("stall","interrupt","offline"):
    (where/".pending-00001-fixture").write_bytes(b"retain")
    Path("ready").write_text(str(os.getpid()))
    time.sleep(20)
if mode=="wait" and (verify or summary):
    time.sleep(.8)
if mode=="badverify" and verify:
    sys.exit(18)
"""
CLOUD = """
import os,sys,time,shutil
from pathlib import Path
_,storage,cp,archive,checksum,dest,guard = sys.argv
if (storage,cp,guard)!=("storage","cp","--if-generation-match=0"):
    sys.exit(92)
mode = os.environ["TEST_MODE"]
name = Path(archive).stem
if mode=="stall" and "-live-" in name:
    Path("blocked").write_text(str(os.getpid()))
    time.sleep(20)
if mode=="offline" or (mode=="endfail" and "-end-" in name):
    sys.exit(43)
folder = Path("received")/name
folder.mkdir(parents=True,exist_ok=False)
for f in [archive,checksum]:
    shutil.copyfile(f,folder/Path(f).name)
"""

def check(test,name):
    if not test:
        raise AssertionError(name)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def gone(pidfile):
    try:
        os.kill(int(pidfile.read_text()),0)
    except ProcessLookupError:
        return True
    return False

def packets(where):
    data = {}
    for p in where.glob("*/*.tgz"):
        check(p.with_suffix(".sha256").read_text()==f"{digest(p.read_bytes())}  {p.name}\n",
              "packet checksum")
        with tarfile.open(p,"r:gz") as tar:
            data[p.stem] = {f.name:tar.extractfile(f).read() for f in tar if f.isfile()}
    return data

def attempt(tag,mode,expected,specs,restore=None,sig=None,limit=7200):
    home = area/tag
    base = home/"audit"
    driver = base/"probes/R/primary_main.py"
    driver.parent.mkdir(parents=True)
    driver.write_text(FAKE)
    fake = home/"bin/gcloud"
    fake.parent.mkdir()
    fake.write_text("#!"+sys.executable+"\n"+CLOUD)
    fake.chmod(0o700)
    env = dict(HOME=str(home),PATH=str(fake.parent),R_DEST="gs://fixture/unique-"+tag,
               TEST_MODE=mode,PYTHONDONTWRITEBYTECODE="1",LANG="C.UTF-8")
    if restore is not None:
        d,sha = restore
        env.update(R_RESTORE=str(d),R_RESTORE_SHA256=sha)
    proc = subprocess.Popen([sys.executable,"-B","-u","-c",BOOT,str(helpers),"dummy","1",
                             "rmain-"+tag,"a"*40,str(limit),"12",*specs],
                             cwd=base,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    try:
        if sig:
            deadline=time.monotonic()+5
            while not (base/"ready").exists() and proc.poll() is None and time.monotonic()<deadline:
                time.sleep(.02)
            check((base/"ready").exists(),"signal readiness")
            proc.send_signal(sig)
        output=proc.communicate(timeout=12)[0].decode()
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=6)
    check(proc.returncode==expected,f"{tag} rc {proc.returncode}, expected {expected}. {output}")
    if mode=="stall":
        check("snapshot deadline exceeded" in output,"wrong watchdog branch")
    if (base/"ready").exists():
        check(gone(base/"ready"),"worker survived cancellation")
    log=(base/"calls").read_text().splitlines() if (base/"calls").exists() else []
    return packets(base/"received"),log,home

def emergency(pkts):
    matches = [items for name,items in pkts.items() if "-emergency-" in name]
    check(len(matches)==1,"single emergency packet")
    files=matches[0]
    check(any(f.endswith("supervisor.status") for f in files),"supervisor status")
    check(any(f.endswith(".stderr") and b"synthetic stderr" in v for f,v in files.items()),"stderr")
    check(any(f.endswith(".log") and b"synthetic stdout" in v for f,v in files.items()),"stdout")
    return files

def restore_set(tag,files):
    path = area/tag
    path.mkdir()
    content = ""
    for name,value in files.items():
        (path/name).write_bytes(value)
        content += f"{digest(value)}  {name}\n"
    raw = content.encode()
    (path/"SHA256SUMS").write_bytes(raw)
    return path,digest(raw)

helpers = Path("briefs").resolve()
with tempfile.TemporaryDirectory(prefix="fake-r-") as temp:
    area = Path(temp).resolve()
    scope = ["giant90:0:1"]
    check(not attempt("invalid","ok",65,scope+["badcell"])[1],"late invalid cell")
    check(not attempt("budget","ok",75,["giant90"],limit=3600)[1],"reservation")
    print("PASS full preflight and reservation")
    pkts,log,_=attempt("complete","wait",0,["giant90"])
    check("verify giant90 0 12" in log and "summary giant90 0 12" in log,"whole cell")
    check(all(any(op+"-" in p and "-live-" in p for p in pkts) for op in ("verify","summary")),
          "live verification and summary")
    check(sum(f.endswith(".json.gz") for d in pkts.values() for f in d)==12,"published exactly once")
    print("PASS worker verification summary watchdog and checksums")
    pkts,_,home=attempt("stall","stall",76,scope)
    check(gone(home/"audit/blocked"),"blocked uploader survived")
    files=emergency(pkts)
    path="runs/R-primary-main/main/giant90/00000.json.gz"
    check(files[path]==b"giant90-0" and any("/.pending-" in f for f in files),"pending and unsent")
    check(any(f.endswith("giant90-0.status") and v==b"76\n" for f,v in files.items()),"deadline status")
    print("PASS stalled transfer stops worker and preserves outstanding files")
    # Independent authenticated fixture for restore. Never use a packet with pending files.
    pkts,_,_=attempt("failure","endfail",76,scope)
    clean=emergency(pkts)
    check(clean[path]==b"giant90-0","failed end upload marked sent")
    snapshot=restore_set("restored",{"giant90-00000.json.gz":clean[path]})
    check(not attempt("outsider","ok",65,["giant90:1:2"],restore=snapshot)[1],
          "chunk outside assignment")
    pkts,log,_=attempt("recovered","ok",0,["giant90:0:2"],restore=snapshot)
    check(log==["verify giant90 0 1","fit giant90 0 2","published giant90 1","verify giant90 0 2"],
          "resume did not skip exactly the verified file")
    check(not any(path in data for data in pkts.values()),"restored chunk uploaded again")
    check(not attempt("tampered","ok",65,scope,restore=(snapshot[0],"0"*64))[1],"manifest digest")
    wrong=restore_set("wrong",{"giant90-00000.json.gz":b"wrong"})
    check(attempt("wrongrestore","ok",17,["giant70",*scope],restore=wrong)[1]==["verify giant90 0 1"],
          "restored bytes bypassed verification")
    print("PASS failed final transfer recovery exact range and restore rejection")
    emergency(attempt("verifyfail","badverify",18,scope)[0])
    for tag,sig in [("term",signal.SIGTERM),("int",signal.SIGINT),("hup",signal.SIGHUP)]:
        pkts,_,_=attempt(tag,"interrupt",128+sig,scope,sig=sig)
        check(path in emergency(pkts),"signal dropped chunk")
    print("PASS failed verification and TERM INT HUP preservation")
    pkts,_,home=attempt("outage","offline",76,scope)
    check(not pkts,"offline simulator")
    spool=home/"snapshots-rmain-outage"
    # Read the private local packet after both remote sends failed.
    local={}
    for p in spool.glob("*-emergency-*.tgz"):
        check(p.with_suffix(".sha256").read_text().split()[0]==digest(p.read_bytes()),"fallback digest")
        with tarfile.open(p,"r:gz") as tar:
            local[p.stem]={f.name:tar.extractfile(f).read() for f in tar if f.isfile()}
    check(path in emergency(local),"local retained bytes")
    print("PASS offline checksummed emergency spool")
    print("PASS R wrapper smoke only")
SMOKE_PY
