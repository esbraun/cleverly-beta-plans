"""Generate an unapplied unified diff in evidence/build. Never writes to either library tree.
Run from the checkout parent with tmle/src and tmle on PYTHONPATH.
"""
import csv
import difflib
from pathlib import Path
from collections import Counter
import cleverly
from cleverly import _inference_status as S, _longitudinal_floors as F
from tests.studies import clustered_panel_laws as law

here=Path(__file__).resolve().parent
row=here.parents[1]
tree=Path("tmle")
assert Path(cleverly.__file__).resolve().is_relative_to(tree.resolve()/"src")
print("tmle/src/cleverly/__init__.py")
def rows(file):
    with (row/"probes/rev4"/file).open(encoding="utf8") as f:
        return list(csv.DictReader(f))
raw={S.PanelDesign(*d):d for f,d,x in F.FLOORS}
names={d.package:d.name for d in law.DESIGNS}
def key(f,d,k):return f,names[S.PanelDesign(*d)],k
def package(q):return q[0],law.DESIGNS_BY_NAME[q[1]].package,q[2]
def rawkey(q):
    f,d,k=package(q)
    return f,raw[d],k
entries=rows("entries.csv")
frozen={(x["family"],x["design"],x["kind"]):int(x["shipped"]) for x in entries}
assert len(frozen)==len(entries)==281
models={q for q in frozen if q[2].startswith("msm_")}
shared=frozen.keys()-models
unverified={(f,names[d],k) for f,d,k in S.UNMEASURED_LONGITUDINAL_ENTRIES}
direct=models-unverified
assert (len(shared),len(models),len(direct))==(187,94,60)
g07=shared-unverified
assert len(g07)==2 and {q[1] for q in g07}=={"k2_l2_censored_end"}
assert {q[2] for q in g07}=={"rule_contrast","rule_mean"}
queue=[x for x in rows("order.csv") if x["selected"]=="1"]
assert [int(x["rank"]) for x in queue]==list(range(1,15))
queued={x["design"] for x in queue if x["study"]=="designs"}
static={q for q in unverified if q[1] in queued and q[2].startswith(("arm_","contrast_","policy_"))}
measured={key(f,d,k) for (f,d),ks in F.MEASURED_KINDS.items() for k in ks}-g07
assert (len(queued),len(static),len(measured))==(9,44,4)
old={(f,names[d],k):v for (f,d,k),v in S.LONGITUDINAL_ESTIMAND_FLOORS.items()}
point={
 ("tmle_in_sample","regime_mean"):30,("tmle_in_sample","regime_contrast"):15,
 ("tmle_stacked","regime_mean"):30,("tmle_stacked","regime_contrast"):9,
 ("tmle_stacked","learned_rule_contrast_static"):39,
 ("tmle_fold_evaluated","regime_mean"):20,("tmle_fold_evaluated","regime_contrast"):8,
 ("tmle_fold_evaluated","learned_rule_contrast_static"):30,
 ("tmle_fold_evaluated","learned_rule_mean"):39,
}
assert all(S.POINT_ESTIMAND_FLOORS[q]==v for q,v in point.items())
def default_maxima(pairs):
    out={}
    for q,v in pairs:
        if v is not None:out[q]=max(out.get(q,0),v)
    return out
means=default_maxima([(key(f,d,k),v) for f,d,vs in F.FLOORS for k,v in zip(S._longitudinal_kinds(d),vs,strict=True)]+[(key(f,d,k),v) for f,d,k,v in F.ENTRY_RAISES])
links=default_maxima((key(f,d,k),v) for f,d,vs in (*F.MODEL_FLOORS,*F.MODEL_ENTRY_RAISES) for k,v in zip(F.MODEL_KINDS,vs,strict=True))
special=names[S.IN_SAMPLE_LTMLE_DESIGN]
def finish(base,provisional,complete=(),raises=()):
    # Rebuild before inheritance. A complete result replaces any provisional mark.
    done=default_maxima(complete)
    fixed=default_maxima([*base.items(),*done.items(),*raises]+[(q,40) for q in provisional if q not in done])
    final=fixed.copy()
    for f,n,k in fixed:
        if not k.startswith("msm_"):continue
        if k=="msm_identity":
            final[f,n,k]=max(fixed[f,n,k],*(v for (g,m,j),v in fixed.items() if (f,n)==(g,m) and not j.startswith("msm_")))
        if n==special:final[f,n,k]=max(final[f,n,k],fixed[f,n,"arm_mean_always_never"])
    return final
marks={key(*q) for q in F.UNMEASURED_ENTRIES}|g07|direct
final=finish(means|links,marks)
assert old.keys()==final.keys()
assert {q for q in old if final[q]!=old[q]}==direct|g07
assert all(final[q]==40 for q in frozen)
assert all(final[q]==old[q] for q in measured)
print("frozen 281, shared rises 2, model rises 60, point rises 9, static replacements in queue 44")
# T9f arithmetic checks on copies of the raw inputs. No study or pilot.
a=("ltmle_in_sample","k1_l2_censored_end","rule_mean")
identity=(*a[:2],"msm_identity")
pilot=("ltmle_in_sample","k2_l2_none_survival","rule_mean")
assert any(x["family"]==pilot[0] and x["design"]==pilot[1] and x["kind"]==pilot[2] and x["pilot"]=="1" for x in entries)
for overlay in ({a,pilot},set(frozen)):
    result=finish(means|links,overlay)
    assert result[a]==result[identity]==result[pilot]==40
for q in means:
    items=[(q,40),(identity,7),(identity,6),(q,means[q])]
    result=finish(means|links,set(),raises=items)
    assert result==finish(means|links,set(),raises=items[::-1])
    for model in links:
        if model[:2]!=q[:2]:continue
        if model[2]=="msm_identity" or q[1:]==(special,"arm_mean_always_never"):
            assert result[model]==40
base=means|links
restored=finish(base,{a},[(a,means[a])])
assert restored==finish(base,set()) and restored[identity]<40 and restored[a]<40
assert finish(base,{a})[identity]==40
other=(*a[:2],"arm_mean_always_never")
assert other in base
assert finish(base,{a},[(a,means[a]),(other,39)])[identity]>=39
print("T9f all single shocks",len(means),"two orders, special links, complete restoration, incomplete and higher static PASS")
patch=[]
def edit(name,change):
    original=(tree/name).read_text(encoding="utf8")
    changed=change(original)
    assert changed!=original,name
    if name.endswith(".py"):compile(changed,name,"exec")
    patch.extend(difflib.unified_diff(original.splitlines(True),changed.splitlines(True),"a/"+name,"b/"+name))
def literal(keys,indent="    "):
    return "{\n"+"".join(indent+repr(q).replace("'",'"')+",\n" for q in sorted(keys))+indent[4:]+"}"
def raw_tables(s):
    section='        "rule_contrast",\n        "rule_mean",\n'
    assert s.count(section)==1
    return s.replace(section,"").replace('    "UNMEASURED_ENTRIES",','    "UNMEASURED_ENTRIES",\n    "UNMEASURED_MODEL_ENTRIES",')+'\n\n#: Direct working-model marks, separate from those inherited from the plan entries.\nUNMEASURED_MODEL_ENTRIES: Final[frozenset[tuple[str, Design, str]]] = frozenset(\n    '+literal(map(rawkey,direct),"        ")+"\n)\n"
edit("src/cleverly/_longitudinal_floors.py",raw_tables)
def status(s):
    start=s.index("    for name, key, raised in _longitudinal_floors.MODEL_ENTRY_RAISES:")
    s=s[:start]+'''    if (family, design, kind) in _longitudinal_floors.UNMEASURED_MODEL_ENTRIES:
        measured = max(measured, FEW_CLUSTER_THRESHOLD)
'''+s[start:]
    start=s.index("    entries |= {",s.index("def _model_floor("))
    end=s.index("    entries |= {",start+1)
    s=s[:start]+'''    for name, key, entry, floor in _longitudinal_floors.ENTRY_RAISES:
        if (name, key) == (family, design):
            entries[entry] = max(entries[entry] or 0, floor)
'''+s[end:]
    s=s.replace("POINT_ESTIMAND_FLOORS: Final[Mapping[","_MEASURED_POINT_FLOORS: Final[Mapping[",1)
    start=s.index("#: The interval floor of each measured ``LTMLE``")
    s=s[:start]+'''_UNMEASURED_POINT_ENTRIES: Final = frozenset(
    '''+literal(point,"        ")+'''
)

POINT_ESTIMAND_FLOORS: Final[Mapping[tuple[str, str], int]] = MappingProxyType(
    dict(_MEASURED_POINT_FLOORS) | dict.fromkeys(_UNMEASURED_POINT_ENTRIES, FEW_CLUSTER_THRESHOLD)
)


def _direct_floors() -> dict[tuple[str, PanelDesign, str], int]:
    """Apply the largest direct raise for each present mean or contrast."""
    entries = {
        (family, PanelDesign(*design), kind): floor
        for family, design, floors in _longitudinal_floors.FLOORS
        for kind, floor in zip(_longitudinal_kinds(design), floors, strict=True)
        if floor is not None
    }
    for family, design, kind, raised in _longitudinal_floors.ENTRY_RAISES:
        key = (family, PanelDesign(*design), kind)
        entries[key] = max(entries[key], raised)
    return entries


'''+s[start:]
    start=s.index("    {",s.index("LONGITUDINAL_ESTIMAND_FLOORS: Final"))
    end=s.index("    | {",s.index("    | {",start)+1)
    s=s[:start]+"    _direct_floors()\n"+s[end:]
    start=s.index(") | frozenset(",s.index("UNMEASURED_LONGITUDINAL_ENTRIES: Final"))
    s=s[:start]+''') | frozenset(
    (family, PanelDesign(*design), kind)
    for family, design, kind in _longitudinal_floors.UNMEASURED_MODEL_ENTRIES
'''+s[start:]
    anchor="        entry = POINT_ESTIMAND_FLOORS.get((family, kind))\n"
    s=s.replace("The keys of :data:`LONGITUDINAL_ESTIMAND_FLOORS` whose 40 clusters are no measurement: the","The unverified 40s include direct model defaults, the")
    s=s.replace("floor and :data:`FEW_CLUSTER_ESTIMAND_STATUS`.","floor and :data:`FEW_CLUSTER_ESTIMAND_STATUS` when verified. A default pending a new run\n    reads 40 and :data:`UNMEASURED_ESTIMAND_STATUS` with the reason\n    ``floor not verified for this version``.")
    return s.replace(anchor,anchor+'''        if (family, kind) in _UNMEASURED_POINT_ENTRIES:
            return (
                FEW_CLUSTER_THRESHOLD,
                UNMEASURED_ESTIMAND_STATUS,
                "floor not verified for this version",
            )
''')
edit("src/cleverly/_inference_status.py",status)
def point_record(s):
    anchor="    assert dict(status.POINT_ESTIMAND_FLOORS) == expected"
    s=s.replace("status.POINT_ESTIMAND_FLOORS[(family, kind)]","status._MEASURED_POINT_FLOORS[(family, kind)]")
    return s.replace(anchor,'''    assert dict(status._MEASURED_POINT_FLOORS) == expected
    raised = '''+literal(point,"        ")+'''
    assert status._UNMEASURED_POINT_ENTRIES == raised
    assert dict(status.POINT_ESTIMAND_FLOORS) == expected | dict.fromkeys(raised, 40)
''')
edit("tests/unit/test_few_cluster_point_estimands_record.py",point_record)
def point_snapshot(s):
    # Capture the installed table before the autouse historical fixture runs.
    start=s.index("@pytest.fixture(autouse=True)")
    return s[:start]+'''_CURRENT_POINT = dict(_inference_status.POINT_ESTIMAND_FLOORS)


def test_unverified_point_floors() -> None:
    changes = {
'''+''.join('        '+repr(q).replace("'",'"')+': '+str(v)+',\n' for q,v in sorted(point.items()))+'''    }
    measured = _inference_status._MEASURED_POINT_FLOORS
    assert {key: measured[key] for key in changes} == changes
    assert _CURRENT_POINT == dict(measured) | dict.fromkeys(changes, 40)
    for family, kind in changes:
        assert _inference_status.estimand_interval_floor(family, kind, longitudinal=False) == (
            40,
            UNMEASURED_ESTIMAND_STATUS,
            "floor not verified for this version",
        )


'''+s[start:]
edit("tests/unit/test_estimand_floor_snapshot.py",point_snapshot)
def long_record(s):
    return s+'''

def test_unverified_longitudinal_entries() -> None:
    assert len(UNMEASURED) == 458
    assert sum(_is_model(key[2]) for key in UNMEASURED) == 98
    for family, design, kind in UNMEASURED:
        assert status.LONGITUDINAL_ESTIMAND_FLOORS[family, design, kind] == 40
        assert status.estimand_interval_floor(
            family, kind, longitudinal=True, design=design
        ) == (40, status.UNMEASURED_ESTIMAND_STATUS, "floor not verified for this version")
'''
edit("tests/unit/test_few_cluster_longitudinal_committed_record.py",long_record)
def fake_point(s):
    anchor='        "POINT_ESTIMAND_FLOORS",'
    return s.replace(anchor,'''        "_UNMEASURED_POINT_ENTRIES",
        _inference_status._UNMEASURED_POINT_ENTRIES - set(entries),
    )
    monkeypatch.setattr(
        _inference_status,
'''+anchor,1)
edit("tests/unit/test_estimand_floors.py",fake_point)

# Only the displayed package tables change. Historic measurements remain intact.
note="""## Floors awaiting verification

An interval withheld because a treatment level has a constant outcome counts
as a miss in this study. Until a complete eligible run replaces each affected
entry, the package uses 40 clusters and records “floor not verified for this
version”. This changes the support label below the floor. It does not change
the estimate or shorten an interval. A measured failure at 40 has no such mark.

The planned runs reuse earlier draws. Earlier results and stopping times
influenced the queue. The fits, pilot decisions and stopping times may change.
Freezing the queue limits discretion. It gives no independent confirmation
and the original error rates do not carry over.

"""
changes="""| Family | Kind | Previous | Default | Reason |
| --- | --- | ---: | ---: | --- |
"""+"".join(f"| `{f}` | `{k}` | {v} | 40 | floor not verified for this version |\n" for (f,k),v in sorted(point.items()))
def point_page(s):
    for k in {q[1] for q in point}:
        i=s.index("| `"+k+"` |")
        j=s.index("\n",i)
        cols=s[i:j].split("|")
        for index,f in enumerate(("tmle_in_sample","tmle_stacked","tmle_fold_evaluated"),2):
            if (f,k) in point:
                assert int(cols[index])==point[f,k]
                cols[index]=" 40 "
        s=s[:i]+"|".join(cols)+s[j:]
    return s.replace("## What raised the shipped floors",note+changes+"\nOnly a complete new run can lower a default. No point study is queued.\n\n## What raised the shipped floors")
pages="docs/technical-reference/method-evidence/few-cluster-"
edit(pages+"point-estimands.md",point_page)
def roadmap(s):
    anchor="A rule mean checks only"
    assert s.count(anchor)==1
    return s.replace(anchor,"""Nine one-visit entries now require 40 clusters for the supported label.
The [point study](technical-reference/method-evidence/few-cluster-point-estimands.md#floors-awaiting-verification)
measured the earlier rule. Only a complete new run can lower these defaults.

"""+changes+"\n"+anchor)
edit("docs/roadmap.md",roadmap)
def grid(s,model):
    lines=s.splitlines(True)
    family=None
    changes=set()
    for i,line in enumerate(lines):
        if line.startswith("#"):
            family={"### In-sample `LTMLE`":"ltmle_in_sample","### Cross-fitted `LTMLE`":"ltmle_cross_fitted"}.get(line.strip())
        if not family or not line.startswith("|"):continue
        cols=line.strip().split("|")
        name=cols[1].strip(" `")
        if name=="design":
            kinds=[x.strip(" `") for x in cols[2:-1]]
        if name not in law.DESIGNS_BY_NAME:continue
        for j,k in enumerate(kinds,2):
            q=(family,name,k)
            if q not in direct|g07:continue
            assert int(cols[j])==old[q]
            changes.add(q)
            cols[j]=" 40 "
        lines[i]="|".join(cols)+"\n"
    assert changes==(direct if model else g07)
    s="".join(lines)
    if model:
        s=s.replace("### Entries above the measured floor","""### Entries above the measured floor

Of the 94 categorical working-model entries previously below 40, 34 already
inherited an unverified floor. The other 60 receive the same mark directly.
An identity link inherits the largest final mean or contrast floor. On one
binary node, each link also inherits the never-mean minimum.
""")
    else:
        i=s.index("Six entries can give")
        j=s.index("### Entries raised after",i)
        s=s[:i]+"""The earlier check of six entries passed all 912 gated cells. Four static
entries keep their measurements. These are the always-versus-never contrast
and the arm means on `k1_l2_none_end` in sample and `k2_l2_censored_end`
cross-fitted. The two cross-fitted rule entries now need a new run. All 187
rule and stochastic entries and 173 other entries carry the unverified
floor. Below it the estimate takes `unmeasured_estimand_plugin`. The nine
queued mean designs also cover 44 unverified static entries.

"""+s[j:]
        s=s.replace("So 358 of","After the new level check, 360 of").replace("why the 358 entries","why those earlier 358 entries")
    return s.replace("## The floors\n",note+"## The floors\n",1)
for model,suffix in enumerate(["longitudinal-designs","longitudinal-msm"]):
    edit(pages+suffix+".md",lambda s:grid(s,model))
(here/"floors.patch").write_text("".join(patch),encoding="utf8",newline="\n")
(row/"release-note.md").write_text("""# Constant outcomes within a treatment level

A plan can have varying outcomes overall while every scored person at one
treatment level has the same outcome. The estimate remains available.
The package withholds the interval for the affected mean or coefficient
and functions that read it. An interval that would have covered can also
be lost. For an event, inspect followers still at risk at the horizon.
If the value is fixed by design, use the known value. Otherwise inspect
a clinically relevant regimen or longer horizon where outcomes vary.

"""+note+changes+"\nOnly a complete new run may lower these defaults. Static known regime means keep their floors.\n",encoding="utf8",newline="\n")
print("Patch prepared only. No library file written.")
# Validate the proposed arithmetic in isolated dictionaries. Do not mutate any
# imported module or materialize any library file.
import ast
from types import SimpleNamespace
proposed={}
source=raw_tables((tree/"src/cleverly/_longitudinal_floors.py").read_text(encoding="utf8"))
exec(compile(source,"<proposed raw values>","exec"),proposed)
sandbox={**vars(S),"_longitudinal_floors":SimpleNamespace(**proposed)}
selection={"_direct_floors","_model_floor","_MEASURED_POINT_FLOORS","_UNMEASURED_POINT_ENTRIES","POINT_ESTIMAND_FLOORS","LONGITUDINAL_ESTIMAND_FLOORS","UNMEASURED_LONGITUDINAL_ENTRIES","estimand_interval_floor"}
for node in ast.parse(status((tree/"src/cleverly/_inference_status.py").read_text(encoding="utf8"))).body:
    name=node.name if isinstance(node,ast.FunctionDef) else node.target.id if isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name) else None
    if name in selection:
        exec(compile("from __future__ import annotations\n"+ast.unparse(node),"<proposed arithmetic>","exec"),sandbox)
        selection.remove(name)
assert not selection
assert sandbox["LONGITUDINAL_ESTIMAND_FLOORS"]=={package(q):v for q,v in final.items()}
assert sandbox["UNMEASURED_LONGITUDINAL_ENTRIES"]=={package(q) for q in unverified|set(frozen)}
for f,d,k in sandbox["UNMEASURED_LONGITUDINAL_ENTRIES"]:
    assert sandbox["estimand_interval_floor"](f,k,design=d,longitudinal=True)==(40,S.UNMEASURED_ESTIMAND_STATUS,"floor not verified for this version")
def check_point(values,reading):
    assert reading==S.POINT_ESTIMAND_FLOORS
    assert values==dict(S.POINT_ESTIMAND_FLOORS)|dict.fromkeys(point,40)
values=dict(sandbox["POINT_ESTIMAND_FLOORS"])
reading=dict(sandbox["_MEASURED_POINT_FLOORS"])
check_point(values,reading)
for f,k in point:
    assert sandbox["estimand_interval_floor"](f,k,longitudinal=False)==(40,S.UNMEASURED_ESTIMAND_STATUS,"floor not verified for this version")
print("isolated check all 628 final floors, 458 marks including 98 model links and nine separate point marks PASS")
def fail(name,fn,*args):
    try:fn(*args)
    except AssertionError:print("FAIL as required",name)
    else:raise AssertionError("survived "+name)
q=next(iter(point))
extra=next(k for k,v in reading.items() if k not in point and v<40)
fixed=next(k for k in reading if k[1]=="known_regime_mean")
fail("missing raise",check_point,values|{q:point[q]},reading)
fail("extra raise",check_point,values|{extra:40},reading)
fail("static changed",check_point,values|{fixed:41},reading)
fail("measurement changed",check_point,values,reading|{q:40})
def same(actual,want):assert actual==want
fail("raw maximum",same,finish(base,set())[identity],finish(base,{a})[identity])
fail("last write",same,dict([(a,40),(a,7)])[a],40)
sp=("ltmle_in_sample",special,"arm_mean_always_never")
fail("identity only",same,finish(base,set())[(*sp[:2],"msm_log")],finish(base,{sp})[(*sp[:2],"msm_log")])
fail("retain provisional",same,finish(base,{a}),restored)
fail("partial accepted",same,restored[a],40)
fail("drop measured static",same,restored[identity],finish(base,set(),[(other,40)])[identity])
for which in ("property only","truncated pilot"):
    fail(which,same,finish(base,set())[pilot],finish(base,{pilot})[pilot])
print("PASS. Patch remains unapplied.")

