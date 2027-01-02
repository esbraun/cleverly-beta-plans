. ~/env.sh
ls ~/x; for i in 1 2 3 4 5 6 7 8; do python -m tests.studies.x441 restore --root ~/x --index $i --output ~/merge/$i >/dev/null; echo "restored $i sealed $(test -f ~/merge/$i/receipt.json && echo yes)"; done
git status --porcelain; ls ~/merge
