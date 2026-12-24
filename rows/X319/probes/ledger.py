"""Write the X319 rows and notes. usage: python ledger.py [--write]"""
import sys, hashlib, re, textwrap
import pandas as pd
from pathlib import Path
from tests.canonical.recorded_before import dated, LEDGER
from tests.canonical.reruns_pending import pending, section, PAGES
from tests.studies.evidence import registry
from tests.unit.test_recorded_before import _note
sys.stdout.reconfigure(line_buffering=True)
r=pd.read_csv(Path(__file__).with_name("reading.csv")); r=r[(r.se_max>1e-10)|(r.inference_moved>0)]
own={}
for x in registry.registered():
    for a in (x.runner_module,x.properties_module): own.setdefault(a.split('.')[-1],set()).add(x.artifact("manifest.json").parent.name)
rec={x.artifact("manifest.json").parent.name:x for x in registry.registered()}
r["dir"]=[own.get(s.rsplit(".",1)[0]) for s in r.study]
print(r[r.dir.isna()].study.unique(), r[r.dir.map(lambda v: v is not None and len(v)>1)][["study","dir"]].drop_duplicates("study").to_string())
r=r[r.dir.notna()].explode("dir")
LINK="../inference.md#leverage-of-a-projection-coefficient"
KIND={"score_assessment":"calibration coefficients","score_assessment_compositions":"calibration coefficients","blip_projection":"blip coefficients","blip_projection_ladder":"blip coefficients","ovb_limit_coverage":"modifier-projection limits"}
CH="X319, the correction of a projection or working-model interval for the rows that decide each coefficient"
old=dated(); text=LEDGER.read_text(); 
for name,g in r.groupby("dir"):
    if name in pending(): print("pending",name); continue
    x=rec[name]; kind=KIND.get(name,"working-model coefficients" if "projection" not in name else "projection coefficients")
    up=max(0.01,round(100*g.se_median.max(),2 if g.se_median.max()<.001 else 1)); fl=int(g.covered_flips.fillna(0).sum()); n=int(g.pairs.sum()); lost=int(g.inference_moved.sum())
    print(name,len(g),"up",up,"flips",fl,"of",n,"withheld",lost,"sparse",int(g["sparse"].sum()))
    fw="changes the coverage of no interval" if fl==0 else "changes whether one interval covers" if fl==1 else f"changes whether {fl} intervals cover"
    pct=f"{up:g} percent"
    st=f"a paired probe of its committed draws at both versions ({n:,} intervals) moves the median standard error of a cell by at most {pct}, moves no point estimate and {fw}; rescaling the committed standard error ratios by the shift leaves every verdict as it is"
    if lost: st+=f"; {lost} fits lose the interval"
    doc,anchor=Path(x.document).name,x.anchor
    sha=hashlib.sha256(x.artifact("manifest.json").read_bytes()).hexdigest()
    say=(f"A paired probe of the committed draws at both versions ({n:,} intervals) moves the median standard error of a cell by at most {pct}, moves no point estimate and {fw}. Rescaling the committed standard error ratios by that shift leaves every verdict as it is, so the result stands.")
    if int(g["sparse"].sum()):
        st+="; some of these fits now carry the `sparse_arm_plugin` label"
        say+=" Some of these fits now carry the `sparse_arm_plugin` label."
    link=f"the [few-row correction]({LINK}) of the {kind} (X319)"
    page=PAGES/doc; body=page.read_text()
    if name in old:
        e=old[name]
        row=next(l for l in text.splitlines() if l.startswith(f"| `{name}` |"))
        moved=e.moved if "standard errors" in e.moved else "standard errors, "+e.moved
        new=f"| `{name}` | `{sha}` | `{doc}#{anchor}` | {e.change}; {CH} | {moved} | {e.stands}; for X319, {st} |"
        text=text.replace(row,new)
        note=_note(e)[1]; flat=" ".join(note.split())
        more=f"The recorded run also predates {link}. "+say
        nn="\n".join(textwrap.wrap(more,98,break_long_words=False,break_on_hyphens=False)); assert body.count(note)==1
        body=body.replace(note,note.rstrip("\n")+"\n\n"+nn)
    else:
        text=text.rstrip("\n")+f"\n| `{name}` | `{sha}` | `{doc}#{anchor}` | {CH} | standard errors, interval limits and coverage of its {kind} | {st} |\n"
        flat=f"**Recorded before** {link}. {say} The [recorded-before ledger](https://github.com/esbraun/cleverly-tmle/blob/main/tests/canonical/recorded-before.md) identifies the recorded run."
        nn="\n".join(textwrap.wrap(flat,98,break_long_words=False,break_on_hyphens=False))
        lines=body.splitlines(); s,_=section(page,anchor)
        lines[s+1:s+1]=["",nn] ; body="\n".join(lines)+"\n"
        body=re.sub(r"\n{3,}","\n\n",body)
    if "--write" in sys.argv: page.write_text(body)
if "--write" in sys.argv: LEDGER.write_text(text)
