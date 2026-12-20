"""X182-F5 prospective gates. Separate excluded pilot, zero-fit smoke, reviewed production."""
from copy import deepcopy
import json
import math
from pathlib import Path
import resource
import sys
import time

from bounds import emit, truth
from bounds_control import OPEN, PILOT_BLOB, PILOT, compare, expected, mutants
from bounds_main import environment
from bounds_next_data import COUNT, attempt, issues, validate_item
from bounds_plan import AUDIT, CELLS, check
from bounds_stats import controls
from primary_main import canonical, rates, revision, validate

OUT = AUDIT/"runs/R-bounds"
CONTROL = "d3163b6e94e86328f1248fd1da1f72c420abcbd8"
PROTOCOL = "X182-F5-p13-prospective-v1"
FILES = ("R-bounds-prospective.md","briefs/R-bounds-prospective.md",
         "briefs/R-bounds-control.md","probes/R/bounds_control.py",
         "probes/R/bounds_next.py","probes/R/bounds_next_data.py",
         "probes/R/bounds_next_main.py","probes/R/bounds_next_worker.py")
RELEASE = AUDIT/"briefs/R-bounds-next-release.json"


def blob(path):
    check(path.is_file() and not path.is_symlink(),"missing evidence "+path.name)
    value = revision(path.parent,"hash-object","--no-filters",path.name)
    check(value==revision(path.parent,"rev-parse","HEAD:./"+path.name),"changed "+path.name)
    return value


def packet(name,proof):
    for suffix in ("jsonl","status","stderr","time"):
        path = OUT/(name+"."+suffix)
        proof["blobs"][path.name] = blob(path)
    check((OUT/(name+".status")).read_text().strip()=="0" and
          not (OUT/(name+".stderr")).read_bytes() and
          "Exit status: 0" in (OUT/(name+".time")).read_text(),"wrapper failure "+name)
    return [json.loads(line) for line in (OUT/(name+".jsonl")).read_text().splitlines()]


def paired_gate(events):
    check(len(events)==14 and events[0]["event"]=="start" and
          events[0]["original_supported"]=={"auto":0,"autoomit":0} and
          events[0]["original_gate_passed"] is False and
          events[-1]==dict(event="end",attempts=12,failures=0,original_gate_passed=False,
                           production_released=False),"paired controls incomplete")
    cases = [(j,k,q,b) for j,k in enumerate((125,40)) for q in ("correct","wrong")
             for b in ("auto","mild","tight")]
    for e,(j,k,q,b) in zip(events[1:-1],cases,strict=True):
        r = e["row"]
        validate(r)
        check((e["event"],e["k"],e["q"],e["bound"],e["seed"],e["fitseed"],r["rep"])==
              ("control",k,q,b,18300000+j,18400000+j,j),"paired sequence")
        want = expected(k,b)
        check(e["expected"]==want and not e["errors"] and not compare(r,b,want)
              and e["warnings"]==r["warnings"] and e["outside_rows"]==want["clipped"]
              and e["max_propensity_error"]<=.002 and len(e["arm_counts"])==2 and
              abs(r["count"]-min(e["arm_counts"]))<=1e-7 and
              all((x<160)==want["low"] for x in e["arm_counts"]),"failed paired eligibility")
        edits = mutants(r,b,want)
        check(edits==e["mutants"] and all(edits.values()),"missed paired mutation")
        cell = {"auto":"autoomit","tight":"omit"}.get(b,b) if q=="wrong" else b
        item = dict(row=r,counts=e["arm_counts"],outside=e["outside_rows"],problem="")
        check(not issues(cell,item),"prospective reader missed paired eligibility")
        for label,edit in [("label",dict(label="supported" if r["label"]=="experimental" else "experimental")),
                           ("count",dict(count=r["count"]+1)),
                           ("warning",dict(warnings=[] if r["warnings"] else ["unrelated"])),
                           ("status",dict(status="unrelated")),
                           ("floor",dict(reason=r["reason"].replace("F44","") if want["low"]
                                         else r["reason"]+" F44")),
                           ("auto" if b=="auto" else "truncation",
                            dict(reason=r["reason"]+OPEN if b=="auto" else
                                 r["reason"].replace("no longer doubly robust","")))]:
            check(label in issues(cell,dict(item,row=dict(r,**edit))),"reader missed "+label)


def same_code(prior,proof):
    check(prior["protocol"]==PROTOCOL and prior["original_gate_passed"] is False,"wrong protocol")
    for field in ("library","threads","arch","python","packages","environment","script","brief"):
        check(prior[field]==proof[field],"runtime mismatch "+field)
    check(all(Path(f).name in prior["blobs"] for f in FILES),"missing protocol source")
    for name,value in prior["blobs"].items():
        if name!="short.sh":
            check(proof["blobs"][name]==value,"changed reviewed input "+name)


def evidence(plans):
    proof = environment(plans)
    proof.update(protocol=PROTOCOL,original_gate_passed=False,workers=1)
    for rel in FILES:
        proof["blobs"][Path(rel).name] = blob(AUDIT/rel)
    pilot = packet("pilot",proof)
    paired = packet("control",proof)
    check(proof["blobs"]["pilot.jsonl"]==PILOT_BLOB and pilot[0]["stamp"]["plans"]==PILOT
          and proof["blobs"]["control.jsonl"]=="284ba9ddbc5f80cb46b1417589f315fbaa3b1ee5"
          and paired[0]["stamp"]["plans"]==CONTROL,"historical evidence identity")
    for name,oid in paired[0]["stamp"]["blobs"].items():
        if name not in ("short.sh","R-bounds-pilot-results.md"):
            check(proof["blobs"][name]==oid,"control source mismatch "+name)
    for cell in ("auto","autoomit"):
        rows = [e["row"] for e in pilot[2:-1] if e["cell"]==cell]
        check(len(rows)==6 and all(r["label"]=="experimental" and r["count"]<160 for r in rows),
              "unresolved original eligibility")
    paired_gate(paired)
    controls()
    return proof


def pilot_counts(events):
    n = COUNT["prospective"]
    check(len(events)==n*len(CELLS),"incomplete new pilot")
    stats = {}
    for j,cell in enumerate(CELLS):
        rows = events[n*j:n*(j+1)]
        for i,e in enumerate(rows):
            check(e["event"]=="excluded" and e["cell"]==cell and 0<e["seconds"]<150
                  and 0<e["peak_kib"]<2*1024**2,"pilot index/resources")
            item = e["attempt"]
            validate_item(item,"prospective",i)
            check(not e["issues"] and not issues(cell,item),"pilot issue "+cell)
        count = sum(e["attempt"]["row"]["label"]=="supported" for e in rows)
        stats[cell] = dict(issued=rates(n,n),supported_issued=rates(count,n))
    return stats


def capacity(events,seconds):
    # Keep the original cold-start floor. Check both mixed-law throughput and slowest cell.
    check(math.isfinite(seconds) and seconds>0,"time")
    slow = max(.143233,max(e["seconds"] for e in events))
    worst = max(sum(e["seconds"] for e in events if e["cell"]==cell) for cell in CELLS)
    fit = math.ceil(1.5*max(200*slow,seconds,5*worst))
    fresh = math.ceil(1.5*50*slow)
    return dict(history_fit=fit,history_total=fit+18,chunk=fresh,
                feasible=fit+18<=68 and fresh<=40)


def verify_pilot(events,proof):
    start,end = events[0],events[-1]
    check(start["event"]=="pilot_start" and start["fits_excluded"] is True,"pilot identity")
    same_code(start["stamp"],proof)
    stats = pilot_counts(events[1:-1])
    cap = capacity(events[1:-1],end["seconds"])
    check(end["event"]=="pilot_end" and end["attempts"]==200 and end["rates"]==stats
          and cap==end["forecast"] and cap["feasible"] and end["released"] is False,
          "pilot completion or budget")
    return cap


def pilot(plans):
    proof = evidence(plans)
    emit(event="pilot_start",stamp=proof,fits_excluded=True,truth=truth())
    events = []
    started = time.monotonic()
    for cell in CELLS:
        for i in range(COUNT["prospective"]):
            now = time.monotonic()
            item = attempt("prospective",cell,i)
            e = dict(event="excluded",cell=cell,attempt=item,issues=issues(cell,item),
                     seconds=time.monotonic()-now,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            emit(**e)
            events.append(e)
    seconds = time.monotonic()-started
    cap = capacity(events,seconds)
    stats = pilot_counts(events)
    emit(event="pilot_end",attempts=len(events),seconds=seconds,rates=stats,forecast=cap,released=False)
    check(cap["feasible"],"budget review required")


def reviewed_pilot(plans):
    proof = evidence(plans)
    events = packet("next-pilot",proof)
    proof["capacity"] = verify_pilot(events,proof)
    proof["pilot_plans"] = events[0]["stamp"]["plans"]
    return proof


def required_release(proof):
    return dict(protocol=PROTOCOL,library=proof["library"],pilot_plans=proof["pilot_plans"],
                smoke_plans=proof["smoke_plans"],pilot_blob=proof["blobs"]["next-pilot.jsonl"],
                smoke_blob=proof["blobs"]["next-smoke.jsonl"],original_gate_passed=False,
                review_accepted=True,scope="p13-issued-and-eligibility",minimum_issued=500,
                stages=["history","main","triggered-confirm"])


def accept(release,proof):
    check(canonical(release)==canonical(required_release(proof)),"missing separate release")


def approved(plans,stage):
    check(stage in ("history","main","confirm"),"stage")
    proof = reviewed_pilot(plans)
    smoke = packet("next-smoke",proof)
    check(len(smoke)==2 and smoke[0]["event"]=="smoke_start" and smoke[0]["fits"]==0
          and smoke[1]==dict(event="smoke_end",fits=0,passed=True,released=False),"smoke gate")
    same_code(smoke[0]["stamp"],proof)
    proof["smoke_plans"] = smoke[0]["stamp"]["plans"]
    proof["blobs"][RELEASE.name] = blob(RELEASE)
    accept(json.loads(RELEASE.read_text()),proof)
    proof.update(workers=1 if stage=="history" else 7)
    return proof


def smoke(plans):
    from bounds_next_worker import smoke_adapter
    from bounds_next_main import test_driver
    proof = reviewed_pilot(plans)
    emit(event="smoke_start",stamp=proof,fits=0)
    def rejects(fn,*args):
        try:
            fn(*args)
        except (ValueError,FileExistsError):
            return
        raise ValueError("negative smoke control escaped")
    paired = [json.loads(s) for s in (OUT/"control.jsonl").read_text().splitlines()]
    paired[1]["row"]["label"]="experimental"
    rejects(paired_gate,paired)
    fresh = [json.loads(s) for s in (OUT/"next-pilot.jsonl").read_text().splitlines()]
    rejects(verify_pilot,fresh[:-2]+fresh[-1:],proof)
    changed = deepcopy(fresh)
    changed[1]["attempt"]["row"]["state"]="withheld"
    rejects(verify_pilot,changed,proof)
    changed = deepcopy(fresh)
    changed[-1]["seconds"]=100.
    rejects(verify_pilot,changed,proof)
    dummy = dict(proof,smoke_plans=plans,blobs=dict(proof["blobs"],**{"next-smoke.jsonl":"synthetic"}))
    release = required_release(dummy)
    accept(release,dummy)
    for field,value in (("review_accepted",False),("original_gate_passed",True),
                        ("minimum_issued",499),("pilot_blob","wrong")):
        rejects(accept,dict(release,**{field:value}),dummy)
    smoke_adapter(plans)
    test_driver(proof,rejects)
    emit(event="smoke_end",fits=0,passed=True,released=False)


if __name__=="__main__":
    check(len(sys.argv)==3 and sys.argv[1] in ("pilot","smoke"),"excluded pilot or no-fit smoke only")
    {"pilot":pilot,"smoke":smoke}[sys.argv[1]](sys.argv[2])
