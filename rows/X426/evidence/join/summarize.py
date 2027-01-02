"""Keep test summaries, relative source lines and missing filenames, excluding machine paths."""
import re
from pathlib import Path
out=Path(__file__).parent
for name in ['required','required2','static','static2','near','basefail','lint','extra','nearbase']:
    source=Path(name+'.log')
    if not source.exists():continue
    lines=[]
    for line in source.read_text().splitlines():
        if name in ['lint','docs2'] or re.match(r'^(FAILED |ERROR |E   (FileNotFoundError|AssertionError|AttributeError)|SKIPPED |XFAIL |\d+ (passed|failed|skipped|error))',line):
            line=line.replace(str(Path.cwd())+'/', '')
            lines.append(line)
    (out/((name if name!="near" else "near-results")+".txt")).write_text('\n'.join(lines)+'\n')
