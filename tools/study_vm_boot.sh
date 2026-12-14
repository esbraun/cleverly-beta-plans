#!/bin/bash
# Only bootstrap the host. The runner owns the reviewed commands and the checkout.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get -o Acquire::Retries=3 update -qq
apt-get -o Acquire::Retries=3 install -y -qq git python3-venv
python3 -m venv /opt/study-tools
/opt/study-tools/bin/pip install --quiet uv
ln -sf /opt/study-tools/bin/uv /usr/local/bin/uv
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
{ hostname -s; nproc --all; git --version; uv --version; } >/run/study-ready
gcloud storage cp /run/study-ready "$bucket/$(hostname -s)/ready.txt" --if-generation-match=0
