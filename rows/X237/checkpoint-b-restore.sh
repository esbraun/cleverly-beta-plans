# X237 runner, on a replaced machine only: source after checkpoint-setup.sh and before the relaunch.
# It puts every pushed replicate back into the driver's run folder, oldest first.
R=$HOME/.cache/cleverly/runs
mkdir -p "$R"
for first in /tmp/x237b-ckpt/ckpt/x237b/*.tar.aa; do
  cat "${first%.aa}".* | tar -xf - -C "$R"
done
touch /tmp/x237b-ckpt.last
ls "$R/in-sample-design-width-longitudinal"
