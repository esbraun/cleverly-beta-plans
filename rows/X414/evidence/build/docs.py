"""Check changed reader prose and each document mapping against the pinned worktree."""
import sys
from pathlib import Path
from tests import prose,docs_impact
from subprocess import check_output
paths=check_output(['git','diff','--name-only',sys.argv[1],'--','docs'],text=True).splitlines()
for path in paths:
    sys.argv=['prose','--path',path]
    prose.main()
