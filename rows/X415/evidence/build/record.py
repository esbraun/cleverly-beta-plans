"""Extract concise outcomes without machine-specific output."""
from pathlib import Path
import re
out=Path(__file__).parent
for log in ("full","lint","static","static-base","near","reviewed","core","guards","related"):
    lines=Path(log+".log").read_text().splitlines()
    with (out/(log+".txt")).open("w") as stream:
        for line in lines:
            if (re.search(r'\b(?:passed|failed|xfailed|skipped|deselected)\b',line) and re.search(r'\d+ (?:passed|failed|skipped)',line)) or line.startswith(("FAILED tests/","XFAIL tests/","E   FileNotFoundError","Success:","All checks","3471 ","real\t","user\t","sys\t","collected ","collecting ... collected")) or re.match(r'\d+\.\d+s call|tests/unit/.* (PASSED|SKIPPED|FAILED) ',line):
                line=re.sub(r"'.*?/tests/canonical/","'tests/canonical/",line)
                if not re.search(r"(^|\s)/[a-z]+/",line):print(line,file=stream)
