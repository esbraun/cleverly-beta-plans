set -eu
base=d7144018272e94b2e3b11f8b80809d610d34777d
for file in src/cleverly/inference/{results,influence}.py; do
    echo "$file"
    git diff -U0 "$base"...origin/codex/x413-part3 -- "$file" | grep '^@@'
    git diff -U0 aa07f609 "$base" -- "$file" | grep -E '^@@ .*def (transform_estimate|median_derived|median_estimates|interval_reference)' || true
done
