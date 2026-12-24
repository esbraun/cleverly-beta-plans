#!/usr/bin/env bash
# Linux only. Run bash rows/X314/test_shard.sh from the plans checkout.
# Real process management and wait_run, fake driver, Git and transport.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
[[ $(uname -s) == Linux ]]
export HOME
HOME=$(mktemp -d)
trap 'rm -rf -- "${HOME:?}"' EXIT
base=$HOME/x314
lib=$base/lib
bin=$HOME/bin
mkdir -p "$bin" "$lib/.venv/bin" "$lib/tests/canonical/drtmle-sparse-support"
cp "$here/shard.sh" "$here/../../tools/wait_run.py" "$HOME/"
echo 'REVIEWED = True' > "$lib/tests/canonical/drtmle-sparse-support/regenerate.py"
echo ref > "$base/reference.json"
ref=$(sha256sum "$base/reference.json" | cut -d' ' -f1)
printf 'fixture %040d 1/2\n' 1 > "$base/assignment"
tip=$(printf '%064d' 2)
next=$(printf '%064d' 3)
last=$(printf '%064d' 4)
export PATH="$bin:$PATH"

cat > "$bin/git" <<'EOF'
#!/usr/bin/env bash
case "$1 $2" in
    "symbolic-ref HEAD") echo refs/heads/fixture ;;
    "rev-parse --symbolic-full-name") echo refs/remotes/origin/fixture ;;
    "rev-parse "*) printf '%040d\n' 1 ;;
    "status --porcelain") exit 0 ;;
    "ls-files --eol") echo 'i/lf w/lf' ;;
    "ls-remote --exit-code") printf '%040d\trefs/heads/fixture\n' 1 ;;
    *) exit 1 ;;
esac
EOF
printf '#!/bin/sh\necho study-fixture-s1-of-2\n' > "$bin/hostname"
printf '#!/bin/sh\necho 8\n' > "$bin/nproc"
# Pause the detached session before publishing its identity. Its caller exits.
cat > "$bin/mv" <<'EOF'
#!/usr/bin/env bash
if [[ $1 == "$HOME/x314/pid.tmp" ]]; then
    timeout 30 bash -c 'until [[ -e $HOME/publish ]]; do sleep .05; done'
    [[ -e $HOME/publish ]] || exit 1
fi
exec /bin/mv "$@"
EOF
cat > "$lib/.venv/bin/python" <<'EOF'
#!/usr/bin/env bash
set -eu
case "$1" in
    */wait_run.py) exec python3 "$@" ;;
    */shard_backup.py)
        if [[ $2 == restore ]]; then
            [[ -e $HOME/transferred ]]
            mkdir "$HOME/x314/out"
        elif [[ -e $HOME/finish ]]; then
            [[ $2 == capture && " $* " == *" --final "* ]]
            if [[ ! -e $HOME/rejected ]]; then
                touch "$HOME/rejected"
                exit 1
            fi
            printf '%064d\n' 5
        else
            [[ $2 == capture && " $* " != *" --final "* ]]
            if [[ -e $HOME/late ]]; then printf '%064d\n' 4; else printf '%064d\n' 3; fi
        fi ;;
    -u)
        echo "$$" >> "$HOME/launches"
        if [[ -e $HOME/finish ]]; then
            mkdir "$HOME/x314/out"
            printf '{\n "complete": true,\n "seconds": 1\n}\n' > "$HOME/x314/out/shard.json"
            exit 0
        fi
        echo ' "complete": false,' > "$HOME/x314/out/shard.json"
        (
            touch "$HOME/worker"
            timeout 30 bash -c 'until [[ -e $HOME/write ]]; do sleep .05; done'
            touch "$HOME/late"
        ) &
        wait ;;
    *) exit 1 ;;
esac
EOF
chmod +x "$bin"/* "$lib/.venv/bin/python"

call() { bash "$HOME/shard.sh" "$@"; }
expect() {
    local wanted=$1 rc=0
    shift
    call "$@" > "$HOME/result" 2>&1 || rc=$?
    if [[ $rc != "$wanted" ]]; then
        cat "$HOME/result"
        echo "wanted $wanted got $rc for $1"
        exit 1
    fi
}
await_file() {
    timeout 10 bash -c 'until [[ -e $1 ]]; do sleep .05; done' _ "$1"
}

# Independent clean start. A successful exit still requires final validation.
(
    mkdir "$HOME/completed"
    cp -r "$base" "$HOME/shard.sh" "$HOME/wait_run.py" "$HOME/completed/"
    HOME=$HOME/completed
    base=$HOME/x314
    final=$(printf '%064d' 5)
    touch "$HOME/finish" "$HOME/publish"
    expect 0 start "$ref" root
    await_file "$base/out/shard.json"
    expect 12 check
    grep -Fxq 'process=finished backup=failed' "$HOME/result"
    [[ -e $HOME/rejected && ! -e $base/pending ]]
    expect 10 snapshot
    grep -Fxq "process=finished backup=pending $final finished" "$HOME/result"
    read -r receipt stamp state < "$base/pending"
    [[ $receipt == "$final" && $state == finished ]]
)

expect 1 start "$ref" "$tip"
[[ ! -e $base/started && ! -e $base/out ]]
touch "$HOME/transferred"
expect 0 start "$ref" "$tip"
await_file "$base/pid.tmp"
expect 2 snapshot
[[ ! -e $base/pending && ! -e $HOME/launches ]]
expect 1 start "$ref" "$tip"
touch "$HOME/publish"
await_file "$HOME/worker"
read -r pid born < "$base/pid"
[[ $(cat "$HOME/launches") == "$pid" ]]
echo "$pid $((born+1))" > "$base/pid"
expect 2 snapshot
echo "$pid $born" > "$base/pid"

# Kill only this fixture's driver. Its child must still be able to write.
kill -KILL "$pid"
expect 0 snapshot
grep -Fxq "process=running backup=pending $next running" "$HOME/result"
echo fixture > "$base/uploaded-$next"
expect 0 ack "$next"
grep -q ' running$' "$base/current"
expect 1 start "$ref" "$tip"
touch "$HOME/write"
await_file "$HOME/late"
for _ in {1..100}; do
    if ! ps -eo sid=,stat= | awk -v sid="$pid" '$1==sid && $2 !~ /^Z/ {live=1} END {exit !live}'; then
        break
    fi
    sleep .05
done
expect 11 snapshot
grep -Fxq "process=stopped backup=pending $last stopped" "$HOME/result"
[[ $(cat "$HOME/launches") == "$pid" ]]
echo "shard lifecycle fixture passed"
