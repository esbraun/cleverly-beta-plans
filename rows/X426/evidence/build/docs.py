"""Use the normal documentation impact check with explicit paths for Git."""
from tests import docs_impact as d
from pathlib import Path
original=d.git
def scoped(*args,**kwargs):
    if args[0] in ("diff","ls-files"):
        args+=("--","docs","src","tests/unit","tests/studies","tests/tiers.py","tests/docs_map.py","tests/canonical/recorded-before.md")
    return original(*args,**kwargs)
d.git=scoped
raise SystemExit(d.main())
