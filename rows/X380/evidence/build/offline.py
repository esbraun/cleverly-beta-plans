"""Run the local documentation checks without contacting inventory servers."""
from pathlib import Path
import sys,runpy
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
if sys.argv[1]=='impact':
    import tests.docs_impact as impact
    orig=impact.git
    def paths(*args,**kw):
        if args[0]=='diff':
            args=(*args,'--','src','docs','tests/unit','tests/tiers.py','tests/canonical/recorded-before.md')
        return orig(*args,**kw)
    impact.git=paths
    body="""Docs-waiver: docs/development/testing-strategy.md: The new behavior test joins the existing tier for borrowed law fixtures. No tier rules change.
Docs-waiver: docs/development/pull-requests.md: The single test classification leaves all CI profiles and review procedures unchanged.
Docs-waiver: docs/user-guide/longitudinal-estimators.md: Blip inputs, fit steps, output types and available intervals keep their public contract. The numerical bound is in the inference reference.
Docs-waiver: docs/user-guide/run-time-and-memory.md: The same preflight uses the same budget and fit settings. The linked point and blip memory sections give the new phase counts."""
    report=impact.check("HEAD",body,worktree=True)
    print(impact.render(report,impact.parse_waivers(body)[0],ci=False))
    assert report.ok
else:
    from sphinx.application import Sphinx
    build=Path('../tmp/site')
    app=Sphinx('docs','docs',str(build/'html'),str(build/'doctrees'),'html',confoverrides={'intersphinx_mapping':{}},warningiserror=True,keep_going=True,parallel=1)
    app.build()
    sys.exit(app.statuscode)
