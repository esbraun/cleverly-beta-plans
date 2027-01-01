set -eu
for file in docs/development/releases.md docs/technical-reference/{inference,longitudinal-tmle}.md docs/user-guide/survival.md; do
    python -m tests.prose --path "$file"
done
