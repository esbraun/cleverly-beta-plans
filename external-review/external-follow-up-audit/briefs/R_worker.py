"""R main worker supervisor. Invoked only by R-windows.sh. No estimator imports."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import time

SIZES = dict(giant90=12, giant70=12, equal=20, mix6att=24, mix6=30, mix6no=30,
             mix30=30, ct40=40, ct100=30, att6=200, att15=36, tail10=48, tail15=80,
             rare=700, rare20=30, scale=30, scaleno=30, known=20)
PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
OUT = Path("runs/R-primary-main")
DRIVER = "probes/R/primary_main.py"
LIVE, SEND, POLL = 40., 28., .5
CAP = {"fit":3300, "verify":120, "restore":120, "summary":600}
CLOCK = time.monotonic
SCRIPT = Path(__file__).resolve()


class Hold(Exception):
    def __init__(self, rc, message):
        self.rc = rc
        super().__init__(message)


def require(condition, message, rc=65):
    if not condition:
        raise Hold(rc, message)


def git_clean(root):
    def git(*args):
        return subprocess.check_output(["git","-C",root,*args], timeout=8, text=True).strip()
    require(git("rev-parse","HEAD")==PIN and not git("status","--porcelain"),
            "source checkout failed pin or cleanliness check")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def send(spec):
    # Same watchdog and process group cover compression, checksum and the CLI upload.
    doc = json.loads(spec.read_text())
    name = spec.stem
    arc = spec.with_suffix(".tgz")
    checksum = spec.with_suffix(".sha256")
    with tarfile.open(arc,"x:gz",dereference=True,compresslevel=3) as tar:
        for file, member in doc:
            if not Path(file).is_file() or Path(file).is_symlink():
                raise RuntimeError("unsafe snapshot member")
            tar.add(file,arcname=member,recursive=False)
    with checksum.open("x") as stream:
        stream.write(f"{digest(arc.read_bytes())}  {arc.name}\n")
    dest = os.environ["R_DEST"].rstrip("/")+"/"+name+"/"
    os.execvp("gcloud",["gcloud","storage","cp",str(arc),str(checksum),dest,
                        "--if-generation-match=0"])


def alive(proc):
    if proc is None:
        return False
    proc.poll()
    try:
        os.killpg(proc.pid,0)
        return True
    except ProcessLookupError:
        return False


def stop(proc):
    if not proc:
        return
    for sig in (signal.SIGTERM,signal.SIGKILL):
        if not alive(proc):
            return
        try:
            os.killpg(proc.pid,sig)
        except ProcessLookupError:
            return
        deadline = CLOCK()+1.
        while alive(proc) and CLOCK()<deadline:
            time.sleep(.05)


def memory():
    with open("/proc/meminfo") as stream:
        return next(int(s.split()[1]) for s in stream if s.startswith("MemAvailable:"))


def rss(group):
    # Process-group RSS is a safety log, not a scale measurement.
    total = 0
    for p in Path("/proc").glob("[0-9]*/stat"):
        try:
            fields = p.read_text().rsplit(")",1)[1].split()
            if int(fields[2])==group:
                total += int(fields[21])
        except (OSError,ValueError,IndexError):
            continue
    return total*os.sysconf("SC_PAGE_SIZE")//1024


def assignments(step, requested):
    require(1<=step<=100 and requested,"invalid step or empty assignment")
    cells = {}
    plan = []
    for spec in requested:
        parts = spec.split(":")
        cell = parts[0]
        require(cell in SIZES and cell not in cells,"unknown or repeated cell")
        n = SIZES[cell]
        if len(parts)==1:
            start,end,summary = 0,n,True
        elif parts[1:]==["summary"]:
            start,end,summary = n,n,True
        else:
            require(len(parts)==3 and all(re.fullmatch(r"[0-9]{1,4}",s) for s in parts[1:]),
                    "expected cell, cell:start:stop, or cell:summary")
            start,end = map(int,parts[1:])
            require(0<=start<end<=n,"invalid half-open chunk range")
            summary = False
        cells[cell] = (start,end)
        for i in range(start,end,step):
            plan.append(("fit",cell,i,min(i+step,end)))
        if summary:
            plan.append(("summary",cell,0,n))
    return cells,plan


def restore(cells):
    # Accept only frozen, separately authenticated chunk bytes, never logs or archives.
    src = os.environ.get("R_RESTORE")
    expected = os.environ.get("R_RESTORE_SHA256")
    require((src is None)==(expected is None),"incomplete restore declaration")
    entries = {}
    if src is not None:
        folder = Path(src)
        require(folder.is_absolute() and folder.is_dir() and not folder.is_symlink() and
                not folder.resolve().is_relative_to(Path.cwd().resolve()),"unsafe restore directory")
        manifest = folder/"SHA256SUMS"
        require(manifest.is_file() and not manifest.is_symlink(),"missing restore manifest")
        raw = manifest.read_bytes()
        require(raw and digest(raw)==expected,"restore manifest digest mismatch")
        for line in raw.decode("ascii").splitlines():
            match = re.fullmatch(r"([0-9a-f]{64})  (([a-z0-9]+)-([0-9]{5})\.json\.gz)",line)
            require(match,"invalid restore manifest")
            checksum,name,cell,index = match.groups()
            i = int(index)
            require(cell in cells and i<SIZES[cell] and (cell,i) not in entries,
                    "unassigned, duplicate or invalid restored chunk")
            start,end = cells[cell]
            require(start==end or start<=i<end,"restored chunk outside assigned range")
            file = folder/name
            require(file.is_file() and not file.is_symlink() and digest(file.read_bytes())==checksum,
                    "restore file digest mismatch")
            entries[cell,i] = (file,checksum)
        require({p.name for p in folder.iterdir()}==
                {"SHA256SUMS"}|{f.name for f,_ in entries.values()},"unexpected restore files")
    for cell,(start,end) in cells.items():
        if start==end:
            require(all((cell,i) in entries for i in range(SIZES[cell])),
                    "summary requires every verified chunk")
    checks = []
    restored = set()
    for cell in cells:
        folder = OUT/"main"/cell
        folder.mkdir(parents=True,exist_ok=False)
        begin = None
        for i in range(SIZES[cell]+1):
            if (cell,i) in entries:
                if begin is None:
                    begin = i
                file,checksum = entries[cell,i]
                target = folder/f"{i:05d}.json.gz"
                with file.open("rb") as source,target.open("xb") as dest:
                    shutil.copyfileobj(source,dest)
                require(digest(target.read_bytes())==checksum,"copy failed")
                restored.add(target)
            elif begin is not None:
                checks.append(("restore",cell,begin,i))
                begin = None
    return checks,restored


class Worker:
    def __init__(self,root,elapsed,job,sha,limit,step,*requested):
        require(re.fullmatch(r"rmain-[a-z0-9][a-z0-9-]{0,60}",job),"invalid R attempt")
        require(re.fullmatch(r"[0-9a-f]{40}",sha),"expected full plans SHA")
        require(3600<=int(limit)<=43200 and int(elapsed)>=0,"invalid reservation")
        self.deadline = CLOCK()+int(limit)-int(elapsed)
        self.cells,self.plan = assignments(int(step),requested)
        self.root,self.job,self.sha = root,job,sha
        self.logs = OUT/"logs"/job
        self.spool = Path.home()/("snapshots-"+job)
        self.saved = set()
        self.child = self.sender = None
        self.stopped = None
        self.command_logs = []
        self.status = None
        self.active = False
        self.seq = 0
        self.label = "preflight"
        self.peak = 0

    def interrupt(self,sig,_frame):
        # Only set a flag. Never interrupt Popen before its group ID is recorded.
        if self.stopped is None:
            self.stopped = sig

    def check(self):
        if self.stopped is not None:
            raise Hold(128+self.stopped,"received termination signal")

    def launch_upload(self,phase):
        require(self.sender is None,"concurrent upload",76)
        start = CLOCK()
        name = f"r-{self.label}-{self.seq}-{phase}-{self.job}"
        self.seq += 1
        chunks = sorted(set((OUT/"main").glob("*/*.json.gz"))-self.saved)
        members = [(str(p),str(p)) for p in chunks]
        if phase!="live":
            members += [(str(p),str(p)) for p in sorted(OUT.rglob(".pending-*"))]
        for p in self.command_logs:
            if p.is_file():
                dest = self.logs/"inflight"/name/p.name if phase=="live" else p
                members.append((str(p),str(dest)))
        spec = self.spool/(name+".json")
        with spec.open("x") as stream:
            json.dump(members,stream)
        with spec.with_suffix(".transport").open("xb") as log:
            self.sender = subprocess.Popen([sys.executable,"-B",str(SCRIPT),"--send",str(spec)],
                start_new_session=True,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
        self.upload = (start,name,chunks)

    def poll_upload(self):
        if self.sender is None:
            return
        start,name,chunks = self.upload
        if CLOCK()-start>=SEND:
            raise Hold(76,"snapshot deadline exceeded")
        status = self.sender.poll()
        if status is not None:
            require(status==0,"snapshot upload failed",76)
            self.saved.update(chunks)
            self.sender = None
            print("verified-upload",name,flush=True)

    def drain(self,emergency=False):
        while self.sender is not None:
            if not emergency:
                self.check()
            self.poll_upload()
            if self.sender is not None:
                time.sleep(POLL)

    def emergency(self,rc):
        stop(self.child)
        stop(self.sender)
        self.child = self.sender = None
        if not self.active:
            return
        if self.status and not self.status.exists():
            self.status.write_text(f"{rc}\n")
        status = self.logs/"supervisor.status"
        with status.open("x") as f:
            f.write(f"exit={rc} phase={self.label} peak_KiB={self.peak}\n")
        self.command_logs.append(status)
        try:
            self.launch_upload("emergency")
            self.drain(emergency=True)
        except BaseException:
            stop(self.sender)
            print("HOLD emergency upload incomplete. Preserve local spool and worker outputs.",
                  flush=True)

    def reserve(self,seconds):
        self.check()
        require(self.deadline-CLOCK()>=seconds,"reservation boundary",75)


    def command(self,kind,cell,start,end):
        # Up to one live upload and one terminal upload may remain, even after fast commands.
        self.reserve(CAP[kind]+150)
        git_clean(self.root)
        self.check()
        require(memory()>=8*1024**2,"insufficient free memory at admission",77)
        self.label = cell+"-"+("summary" if kind=="summary" else
                              str(start)+("" if kind=="fit" else "-"+kind))
        prefix = self.logs/self.label
        stdout = prefix.with_suffix(".jsonl" if kind=="summary" else ".log")
        stderr = prefix.with_suffix(".stderr")
        self.status = prefix.with_suffix(".status")
        self.command_logs = [stdout,stderr,self.status]
        self.peak = 0
        options = ["--summary"] if kind=="summary" else ["--start",str(start),"--stop",str(end)]
        if kind in ("verify","restore"):
            options.append("--verify")
        args = [sys.executable,"-B","-u",DRIVER,"main",str(OUT),cell,"--plans",self.sha,*options]
        print("starting",kind,cell,start,end,flush=True)
        self.check()
        with stdout.open("xb") as out,stderr.open("xb") as err:
            self.child = subprocess.Popen(args,start_new_session=True,stdin=subprocess.DEVNULL,
                                          stdout=out,stderr=err)
        started = last = checked = CLOCK()
        with stderr.open("rb") as errors:
            tail = b""
            while self.child.poll() is None:
                self.check()
                self.poll_upload()
                now = CLOCK()
                require(now-started<CAP[kind],"command deadline",124)
                require(memory()>=3*1024**2,"memory floor",77)
                self.peak = max(self.peak,rss(self.child.pid))
                text = tail+errors.read(65536)
                tail = text[-32:]
                require(b"Traceback" not in text and b"BrokenProcessPool" not in text,
                        "worker stderr error",78)
                if now-checked>=12:
                    n = sum(1 for _ in (OUT/"main"/cell).glob("*.json.gz"))
                    print("published",cell,start,n,flush=True)
                    checked = now
                if now-last>=LIVE:
                    self.launch_upload("live")
                    last = now
                time.sleep(POLL)
        self.check()
        native = self.child.returncode
        require(not alive(self.child),"child left a live descendant",78)
        self.child = None
        require(native==0,"worker command failed",native if native>0 else 128-native)
        require(not list(OUT.rglob(".pending-*")),"unresolved pending checkpoint",78)
        self.drain()
        self.status.write_text("0\n")
        print("peak_KiB",self.peak,flush=True)
        self.launch_upload("end")
        self.drain()
        git_clean(self.root)
        self.check()

    def run(self):
        for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):
            signal.signal(sig,self.interrupt)
        rc = 70
        try:
            git_clean(self.root)
            require(os.environ.get("R_DEST","").startswith("gs://"),"missing destination")
            require(not OUT.exists() and not OUT.is_symlink(),"use a fresh checkout and restore hook")
            self.spool.mkdir(mode=0o700)
            self.logs.mkdir(parents=True)
            checks,restored = restore(self.cells)
            self.active = True
            # Originals came from authenticated archives. Do not use them for any fit until
            # the frozen driver has verified every restored range, including unrelated cells.
            self.saved.update(restored)
            for task in checks:
                self.command(*task)
            for index,task in enumerate(self.plan):
                kind,cell,start,end = task
                if kind=="fit":
                    last = index+1<len(self.plan) and self.plan[index+1][:2]==("summary",cell)
                    self.reserve(CAP["fit"]+CAP["verify"]+240+(CAP["summary"]+90 if last else 0))
                    self.command(*task)
                    self.command("verify",cell,start,end)
                else:
                    self.command(*task)
            self.check()
            rc = 0
        except Hold as exc:
            rc = exc.rc
            print("HOLD",exc,flush=True)
        except BaseException as exc:
            print("HOLD supervisor error",type(exc).__name__,flush=True)
        finally:
            if rc:
                self.emergency(rc)
        if not rc:
            print("finished",self.job,flush=True)
        return rc


def main(args):
    try:
        return Worker(*args).run()
    except Hold as exc:
        print("HOLD",exc,flush=True)
        return exc.rc
    except (ValueError,TypeError):
        print("HOLD invalid arguments",flush=True)
        return 65


if __name__=="__main__":
    if sys.argv[1:2]==["--send"]:
        send(Path(sys.argv[2]))
    else:
        sys.exit(main(sys.argv[1:]))

