set -eu
R=plans/rows/X428
E=$R/evidence/join
tree=$(git -C tmle rev-parse HEAD^{tree})
grep -Fq "$tree" "$R/join-report.md"
test "$(git -C tmle rev-parse HEAD^1)" = 325a6ae3d36588dd45c34cb3aa1e6276390457f7
test "$(git -C tmle rev-parse HEAD^2)" = b97d6ed5250d32c4945825b53043a96fdd3046fd
git -C tmle diff --exit-code HEAD -- src docs tests/studies tests/unit tests/tiers.py tests/docs_map.py
test -z "$(find "$E" -type f -size +1000000c)"
python - <<'PY'
from pathlib import Path
r=Path('plans/rows/X428')
for p in [r/'build-progress.md',r/'join-report.md',*(r/'evidence/join').glob('*')]:
    assert p.is_file() and p.stat().st_size<=1000000,p
    t=p.read_bytes().decode('utf8')
    assert '\r' not in t and not any(s in t for s in ['/dev/'+'shm/', '/work'+'space/']),p
assert len((r/'join-report.md').read_text().splitlines())<200
PY
{
 cat "$R/join-report.md"
 printf '\n## Delivery\n\nThe join uses the merge tree above. Patch generation is deferred by request.\n'
 printf 'Start from date -u was Sat Jan  2 02:26:54 UTC 2027.\n'
 printf 'Sites reached were github.com for both repositories and pypi.org and files.pythonhosted.org for locked packages.\n'
 printf '\n## SHA-256 of row files written\n\n~~~text\n'
 (cd "$R" && sha256sum build-progress.md join-report.md evidence/join/*)
 printf '~~~\n\nEnd from date -u was '
 date -u
} >final.md
wc -lc "$R/join-report.md" final.md
