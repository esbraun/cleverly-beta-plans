"""List unit modules with fit inputs and public result readers."""

from pathlib import Path
import re

inputs = re.compile(r"\b(fit|_fit|fitted|result|estimates|estimator|res)\b")
reads = re.compile(
    r"\b(summary|to_frame|to_dict|plot\w*|notes?|note_codes|as_html|as_text|caption|legend)\b"
)
for path in sorted(Path("tests/unit").rglob("test_*.py")):
    text = path.read_text()
    if not inputs.search(text) or not reads.search(text):
        continue
    print(path)
