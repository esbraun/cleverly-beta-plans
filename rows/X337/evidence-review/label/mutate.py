import subprocess, sys, pathlib, os
w=pathlib.Path(sys.argv[1]); F=w/"src/cleverly/longitudinal/estimator.py"; S=w/"src/cleverly/_support.py"
src=F.read_text(); sup=S.read_text()
new = "_label_reads" in src
M={}
if new:
    M["fit: no isotonic expansion"]=(F,"                    model=model is not None,\n                    isotonic=self.isotonic,","                    model=model is not None,\n                    isotonic=False,")
    M["replay: no isotonic expansion"]=(F,"        isotonic=result.config.isotonic,\n    )\n    few =","        isotonic=False,\n    )\n    few =")
    M["replay: components take the contrast's label"]=(F,"few.get(own.name, few[replayed.name])","few[replayed.name]")
    M["replay: no label added"]=(F,"few = {name: few_event_reason(_solve_floors(own)) for name, own in read.items()}","few = dict.fromkeys(read)")
    M["fit: working model per cause"]=(F,"model=model is not None,\n                    isotonic","model=False,\n                    isotonic")
    M["replay: working model per cause"]=(F,"model=result.msm is not None,\n        isotonic","model=False,\n        isotonic")
else:
    M["fit: no isotonic expansion"]=(F,"                if self.isotonic\n                else outcome.reported.contributors","                if False\n                else outcome.reported.contributors")
    M["replay: no isotonic expansion"]=(F,"if result.config.isotonic else contributors","if False else contributors")
    M["replay: no label added"]=(F,"floor=few_event_reason(_solve_floors(read[name]))","floor=None")
M["fit: first draw only"]=(F,"                for outcome in outcomes\n            ],\n        )\n\n        if self._estimator not in","                for outcome in outcomes[:1]\n            ],\n        )\n\n        if self._estimator not in")
M["contrast reads its own regimen only"]=(F,"        contributors[name] = (fit, base)\n","        contributors[name] = (fit,)\n")
M["unknown solve ignored"]=(F,"if any(floor is not None and floor.few_events and id(floor) not in known for floor in floors):","if False:")
M["fit: components keep the whole-fit label"]=(F,"                policy=policy,\n                name=estimate.name,","                policy=policy,\n                name=None if estimate.components is None and policy is None else estimate.name,")
M["fit: components not stamped again"]=(F,"        if components is not None:\n            components = (\n                restamped(","        if False:\n            components = (\n                restamped(")
M["fit: every estimate exempt"]=(F,"updated = with_floor_condition(classification, few, enough)","updated = with_floor_condition(classification, few, frozenset(n for r in repeats for n in r.estimates))")
M["band drops the label (members' labels ignored)"]=(S,"records = [kind_support, *supports]","records = [kind_support]")
M["replicate stamp: whole-fit label"]=(F,"classification, cast(InferenceStatus, status), df, name=name\n                    ),\n                    weights=np.asarray(prepared","classification, cast(InferenceStatus, status), df\n                    ),\n                    weights=np.asarray(prepared")
M["bootstrap: summary ignores the exemption"]=(S,"        classification = for_estimate(classification, estimand)","        pass")
M["restricted mean in replay reads its first risk only"]=(F,"{id(fit): fit for risk in weights for fit in contributors[risk]}.values()","{id(fit): fit for risk in list(weights)[:1] for fit in contributors[risk]}.values()")
del M["fit: components keep the whole-fit label"]
tests=sys.argv[2:]
env=dict(os.environ,OMP_NUM_THREADS="1",PYTHONPATH=f"{w}/src:{w}")
def run():
    p=subprocess.run([sys.executable,"-m","pytest","-q","-x","-p","no:cacheprovider",*tests],cwd=w,env=env,capture_output=True,text=True)
    f=[l for l in p.stdout.splitlines() if l.startswith("FAILED") or l.startswith("ERROR")]
    return p.returncode, (f or p.stdout.splitlines()[-1:])[0][:170]
print("baseline",run(),flush=True)
for n,(f,a,b) in M.items():
    t=f.read_text(); c=t.count(a)
    if not c: print("NOT FOUND",n); continue
    f.write_text(t.replace(a,b))
    try: rc,l=run()
    finally: f.write_text(t)
    print(("killed  " if rc else "SURVIVES"),n,f"[{c}]","|",l,flush=True)
