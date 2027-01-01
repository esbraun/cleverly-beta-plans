cd tmle
# Give Ruff each root outside the artifact tree, plus the edited ledger.
shopt -s nullglob
paths=(src docs scripts tests/*/ tests/*.py *.py *.md tests/canonical/recorded-before.md)
filtered=()
for path in "${paths[@]}"; do
    if [[ "$path" != tests/canonical/ ]]; then filtered+=("$path"); fi
done
ruff check "${filtered[@]}" >../lint.log 2>&1
echo $? >../lint.status
ruff format --check "${filtered[@]}" >../format.log 2>&1
echo $? >../format.status
