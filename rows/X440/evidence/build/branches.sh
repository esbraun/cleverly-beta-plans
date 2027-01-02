exec 3<"$(dirname "$0")/revisions.txt"
for row in 413 414 436 442; do
    read -r ref <&3
    echo "X$row"
    git diff --no-renames --name-only "$(git merge-base HEAD "$ref")" "$ref" -- src/cleverly/longitudinal/{estimator,gformula,regimen,ipsi,sequential}.py src/cleverly/validation/longitudinal.py src/cleverly/inference/{influence,cluster}.py
done
