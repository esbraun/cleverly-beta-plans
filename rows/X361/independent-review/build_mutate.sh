i=$1; file=$2; old=$3; new=$4
D=/tmp/m/$i; mkdir -p $D; cp -r /home/user/cleverly-tmle/src $D/; mkdir $D/tests; for x in /home/user/cleverly-tmle/tests/*; do [ $(basename $x) = canonical ] && ln -s $x $D/tests/ || cp -r $x $D/tests/; done; cp /home/user/cleverly-tmle/pyproject.toml $D/
/tmp/v/bin/python - "$D/src/cleverly/$file" "$old" "$new" <<'P'
import sys; p,o,n=sys.argv[1:]; s=open(p).read(); assert s.count(o)==1,(s.count(o),o); open(p,"w").write(s.replace(o,n))
P
cd $D; PYTHONPATH=$D/src:$D timeout 300 /tmp/v/bin/python -m pytest -q -x tests/unit/test_drtmle_flexible.py -p no:cacheprovider -W ignore > out.txt 2>&1; echo "$i: $(tail -1 out.txt) | $(grep -m1 ^FAILED out.txt|cut -c1-120) | $(PYTHONPATH=$D/src /tmp/v/bin/python -c 'import cleverly;print(cleverly.__file__)')"
