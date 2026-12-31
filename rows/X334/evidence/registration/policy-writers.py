"""Use only the official scoped writers. Run after publication."""
from pathlib import Path
import cleverly
import pandas as pd
import contextlib,io
from tests.studies.canonical_mtp_policy_variance import STUDY,regime_contrast
from tests.studies.evidence import document,interval_audit,asymmetric_audit
from tests.canonical import property_differential as p
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
s=STUDY.slug
out=[]
def note(*args):
    out.append(' '.join(map(str,args)))
    print(out[-1],flush=True)
    Path(__file__).with_suffix('.txt').write_text('\n'.join(out)+'\n',newline='\n')
doc=STUDY.document_path
txt=doc.read_text()
a,b=[pd.read_parquet(STUDY.artifact(k+'.parquet')) for k in ('replicates','property-replicates')]
table=[]
for row in regime_contrast(a,b).itertuples():
    table.append(f"| `{row.scenario}` | `{row.estimand}` | {row.twin_coverage:.3f} | {row.control_coverage:.3f} | {row.difference:.3f} ({row.ci_lower:.3f}, {row.ci_upper:.3f}) | {row.reading} |")
i=txt.index('\n',txt.index('| ---',txt.index('| twin | estimand')))+1
doc.write_text(txt[:i]+'\n'.join(table)+txt[txt.index('\n\n',i):],newline='\n')
note(document.fill(STUDY))
for audit in interval_audit,asymmetric_audit:
    def others():
        df=audit.read_screen()
        return df[df.study!=s].reset_index(drop=True)
    before=others()
    path=audit.write_screen({s})
    pd.testing.assert_frame_equal(before,others(),check_exact=True)
    note(path.name,len(before),'other rows identical')
def rest():
    df=p.read_bindings()
    return df[df.subject!=s].reset_index(drop=True)
prior=rest()
for flag in ['--bindings','--write']:
    f=io.StringIO()
    with contextlib.redirect_stdout(f):
        assert not p.main([flag,'../scratch/policy-bindings','--subjects',s])
    note(f.getvalue().strip().replace(str(Path.cwd()),'tmle'))
pd.testing.assert_frame_equal(rest(),prior,check_exact=True)
note(len(prior),'other witnesses identical')
