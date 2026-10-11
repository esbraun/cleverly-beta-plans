from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/tests/unit/test_contrast_conveniences.py")
s = p.read_text(encoding="utf-8")
pairs = [
    (
        '''            match=(
                "a ratio compares two levels, and 'ate' is reported on the 'difference' "''',
        '''            match=re.escape(
                "a ratio compares two levels, and 'ate' is reported on the 'difference' "''',
    ),
    (
        '''            match=(
                "an odds ratio compares two probabilities, and this fit's outcome family is "''',
        '''            match=re.escape(
                "an odds ratio compares two probabilities, and this fit's outcome family is "''',
    ),
    (
        '''            match="an end-of-study fit reports means, not a survival curve. Drop view=",''',
        '''            match=re.escape(
                "an end-of-study fit reports means, not a survival curve. Drop view="
            ),''',
    ),
    ('match="a ratio of two\\ncoefficients|a ratio of two"', 'match="a ratio of two"'),
    (
        '''            match=(
                "a ratio-scale estimate already carries the log transform. Pass "''',
        '''            match=re.escape(
                "a ratio-scale estimate already carries the log transform. Pass "''',
    ),
    ("zip(grid.SUPPORT, grid.PROBS)", "zip(grid.SUPPORT, grid.PROBS, strict=True)"),
    (
        '''            match=(
                "RMST sums a survival curve, and this fit reports one end-of-study mean of "''',
        '''            match=re.escape(
                "RMST sums a survival curve, and this fit reports one end-of-study mean of "''',
    ),
]
for old, new in pairs:
    assert s.count(old) == 1, old[:70]
    s = s.replace(old, new)
if "\nimport re\n" not in s:
    s = s.replace("import warnings\nfrom typing import Any\n", "import re\nimport warnings\nfrom typing import Any\n")
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
