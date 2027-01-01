set -eu
base=ab7b9df6ae9d323ca24831803b1a2ad1e06a211b
git diff --name-only "$base" -- src docs tests/unit tests/studies tests/diagnostics >../changed-branch
for name in x372 x373 x379 x405 x413 x385-transform-loss x385-ratios-events x385-study-readers interval-reference
do
    echo "codex/$name"
    if git fetch --filter=blob:none origin "codex/$name" >"../fetch-$name" 2>&1
    then
        git diff --name-only "$(git merge-base "$base" FETCH_HEAD)" FETCH_HEAD -- src docs tests/unit tests/studies tests/diagnostics >../branch-files
        grep -Fx -f ../changed-branch ../branch-files || true
    else
        tail -1 "../fetch-$name"
    fi
done
