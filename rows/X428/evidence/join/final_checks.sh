set -eu
folder=plans/rows/X428/evidence/join
python "$folder/scope.py" >"$folder/scope.txt"
python "$folder/widths.py" >"$folder/widths.txt"
for n in 399 426 428; do
 cmp "$folder/base$n.txt" "$folder/side$n.txt"
 cmp "$folder/base$n.txt" "$folder/tmle$n.txt"
done
cd tmle
for path in docs/technical-reference/{inference,evidence,policy-ratio-interval}.md docs/development/releases.md; do
 python -m tests.prose --path "$path"
done >"../$folder/prose.txt"
python "../$folder/docs_impact.py" --base HEAD^1 --worktree --body-file "../$folder/waivers.md" >"../$folder/impact.txt"
