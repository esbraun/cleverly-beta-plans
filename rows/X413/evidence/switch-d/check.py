"""Run from a library checkout. Review output manually for theory exceptions."""
from pathlib import Path
import re

checks = {
    'development/releases': ['support_reason','OutcomeTailWarning','assumptions'],
    'technical-reference/validation-methods': ['poor_overlap','limits_bind','heavy_tail'],
    'technical-reference/evidence': ['reading-output.md#cautions'],
    'architecture-invariants': ['reading-output.md#cautions'],
    'development/method-benchmarking': ['0.925', '7%'],
}
errors = 0
for page, terms in checks.items():
    text = Path('docs',page+'.md').read_text()
    for term in terms:
        if term not in text:
            print(page, 'missing', term)
            errors += 1
print(errors, 'missing references')
raise SystemExit(bool(errors))
