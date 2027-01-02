. ~/env.sh
test ! -e ~/merge/results; test ! -e ~/merge.out; test -z "$(git status --porcelain)"
set +e; date -u +%FT%TZ > ~/merge.time
/usr/bin/time -v true 2>/dev/null
SECONDS=0; python -m tests.studies.x441 merge --root ~/merge --output ~/merge/results > ~/merge.out 2>&1; rc=$?
echo "exit $rc seconds $SECONDS" | tee -a ~/merge.time; cat ~/merge.out; ls -l ~/merge/results | cut -d' ' -f5-; (cd ~/merge/results && sha256sum *) | tee ~/results.sha256
S=$(date -u +%Y%m%dT%H%M%SZ); tar -C ~/merge -czf ~/merge-$S.tgz results; cp ~/merge-$S.tgz ~/m.tgz; sha256sum merge-$S.tgz 2>/dev/null; (cd ~; sha256sum merge-$S.tgz > merge-$S.sha256); gcloud storage cp ~/merge-$S.tgz ~/merge-$S.sha256 ~/merge.out ~/merge.time ~/results.sha256 $BUCKET/$(hostname -s)/merge-$S/ --if-generation-match=0 2>&1 | tail -1
echo MERGE_ENDED
