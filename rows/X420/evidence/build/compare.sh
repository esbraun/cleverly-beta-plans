set -eu
e=$1
for script in control routes options wrappers; do
    for side in base build; do
        root=base
        if [ "$side" = build ]; then root=tmle; fi
        (cd "$root"; export PYTHONPATH="$PWD/src:$PWD"; python -B "../$e/$script.py" "$side") >"$script.$side"
    done
    if [ "$script" != control ]; then cmp "$script.base" "$script.build"; fi
    sha256sum "$script.base" "$script.build"
done
