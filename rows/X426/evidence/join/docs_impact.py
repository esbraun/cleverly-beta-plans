"""Keep git diff inside the code, docs, test sources and changed ledger."""
from tests import docs_impact as impact
original=impact.git
def scoped(command,*args,**kwargs):
    if command=="diff":
        args+=("--","src","docs","README.md","tests/unit","tests/studies","tests/tiers.py","tests/docs_map.py","tests/canonical/recorded-before.md")
    return original(command,*args,**kwargs)
impact.git=scoped
raise SystemExit(impact.main())
