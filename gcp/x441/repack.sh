#!/bin/bash
set -eu; mkdir ~/pub; cd ~/pub
for i in 1 2 3 4 5 6 7 8; do
 tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@0 -C ~/x/$i -cf - . | gzip -n > shard-$i.tgz
 mkdir /tmp/r$i; tar -xzf shard-$i.tgz -C /tmp/r$i; diff -r ~/x/$i /tmp/r$i; rm -r /tmp/r$i
done
sha256sum *.tgz > SHA256SUMS; cat SHA256SUMS; du -sh .
zcat shard-1.tgz | head -c 20000000 | grep -aciE 'braun|eric_' || true
