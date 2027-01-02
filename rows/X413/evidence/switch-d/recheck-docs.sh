e=plans/rows/X413/evidence/switch-d
(time bash "$e/build.sh") >reviewsphinx.log 2>&1
(cd tmle; time ruff format --check $(git diff --name-only)) >reviewformat.log 2>&1
(cd tmle; time for f in $(cat ../"$e/revised.txt"); do python -m tests.prose --path "$f"; done) >reviewprose.log 2>&1
