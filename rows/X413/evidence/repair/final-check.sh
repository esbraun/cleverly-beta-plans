# Run from library root on the repaired branch.
set -eu
git add -A -N
git diff --binary be5b4277491bddf5310b242d5c5df35c241e9a00 > ../patch-8.diff
cmp ../patch-7.diff ../patch-8.diff
git diff --quiet HEAD
git diff --cached --quiet HEAD
git diff --check be5b4277491bddf5310b242d5c5df35c241e9a00 -- src tests/unit tests/studies
sha256sum ../patch-8.diff
wc -c ../patch-8.diff
