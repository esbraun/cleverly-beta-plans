set -eu
R=plans/rows/X428
F=$R/evidence/repair
test "$(git -C tmle rev-parse HEAD^1)" = 661e052e653f6b04ae046305f353f9af09c9795f
test "$(git -C tmle rev-list --first-parent --count 325a6ae3..HEAD)" = 2
tree=$(git -C tmle rev-parse HEAD^{tree})
grep -Fq "$tree" "$R/repair-report.md"
git -C tmle diff --exit-code HEAD -- src docs tests/unit tests/studies
git -C tmle diff --check HEAD^ HEAD -- src docs tests/unit tests/studies
python - <<'PY'
from pathlib import Path
r=Path("plans/rows/X428")
for p in [r/"repair-report.md",r/"build-progress.md",r/"runner-brief-x428.md",*(r/"evidence/repair").glob("*")]:
    assert p.is_file() and p.stat().st_size<1000000,p
    s=p.read_bytes().decode("utf8")
    assert "\r" not in s and not any(x in s for x in ["/dev/"+ "shm/","/work"+"space/","/ho"+"me/"]),p
assert len((r/"repair-report.md").read_text().splitlines())<80
PY
{
 cat "$R/repair-report.md"
 printf '\n## Delivery\n\nStart from date -u was Sat Jan  2 02:47:18 UTC 2027.\n'
 printf 'Site used for the repair was github.com for the review. No push. Patch deferred.\n'
 printf '\n## SHA-256 of row files written\n\n~~~text\n'
 (cd "$R" && sha256sum build-progress.md join-report.md repair-report.md runner-brief-x428.md evidence/join/* evidence/repair/*)
 printf '~~~\n\nEnd from date -u was '
 date -u
} >final.md
wc -lc "$R/repair-report.md" final.md
