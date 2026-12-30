"""Opt-in path restriction for python -m tests.docs_impact. Never request canonical data."""
import os,subprocess
from pathlib import Path
if os.environ.get("X334_DOCS")=="1":
    import cleverly
    assert Path(cleverly.__file__).resolve()==Path.cwd()/"src/cleverly/__init__.py"
    print(Path.cwd().name,"src/cleverly/__init__.py")
    original_run=subprocess.run
    def scoped(args,*a,**kw):
        if isinstance(args,list) and args[0]=="git" and "diff" in args:
            assert "--" not in args
            args=[*args,"--",".",":(exclude)tests/canonical/**"]
        return original_run(args,*a,**kw)
    subprocess.run=scoped
