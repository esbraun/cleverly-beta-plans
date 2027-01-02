cd tmle
E=../plans/rows/X426/evidence/join
python "$E/docs_impact.py" --base HEAD^1^1 --worktree --body-file ../plans/rows/X426/docs-waivers.md >"$E/impact.txt"
echo impact $?
for f in docs/development/releases.md docs/technical-reference/{inference,evidence,method-evidence/ctmle-derivative}.md; do python -m tests.prose --path "$f"; done
