#!/bin/bash
sudo mkdir -p /srv/study && sudo chown "$(id -u):$(id -g)" /srv/study && cp vmrun.sh runloop.sh /srv/study/
export HOME=/srv/study; cd ~; nohup setsid bash vmrun.sh "$@" > ~/out.log 2>&1 < /dev/null & echo GO
