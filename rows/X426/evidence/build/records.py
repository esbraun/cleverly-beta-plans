import hashlib
from tests.studies.evidence.registry import registered
from pathlib import Path
names={line.split()[0] for line in Path(__file__).with_name("count.txt").read_text().splitlines()[:-1]}
for s in registered():
    if s.artifacts.name in names:
        print(s.artifacts.name,hashlib.sha256((s.artifacts/"manifest.json").read_bytes()).hexdigest(),s.document,s.anchor)
