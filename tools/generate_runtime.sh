#!/usr/bin/env bash
# Generate everything the game needs from the preserved SWF, in order: the art,
# the sounds and the scenes. Works on a copy, because the installers rewrite
# main.scene.json, sindri.toml and two scripts, which stay as they are here:
#
#   tools/generate_runtime.sh ../mujaffa-build
#
# Needs Python with cairosvg and Pillow, and ffmpeg.
set -euo pipefail
source_dir="$(cd "$(dirname "$0")/.." && pwd)"
out="${1:?usage: tools/generate_runtime.sh <output folder>}"
if [ -e "$out" ] && [ ! -e "$out/.mujaffa-build" ]; then
  echo "$out exists and is not an earlier build; choose another folder" >&2
  exit 1
fi
rm -rf "$out"
mkdir -p "$out"
touch "$out/.mujaffa-build"
(cd "$source_dir" && git ls-files -z --cached --others --exclude-standard | tar --null --ignore-failed-read -cf - -T -) | tar -xf - -C "$out"
cd "$out"
export PYTHONPATH=tools
python3 tools/swf_art_extract.py mujaffa_3juni_2003.swf reference-art --scale 4
python3 tools/swf_title_extract.py mujaffa_3juni_2003.swf reference-art assets/generated/title --scale 2
python3 tools/install_title_scene.py --project .
python3 tools/prepare_runtime_art.py --project . --scale 4 --install-scene
for step in install_garage_scene install_workshop_parity refine_workshop_chrome \
  install_workshop_interactivity install_showroom install_drive install_workshop_panels swf_sounds install_remaster; do
  python3 "tools/$step.py" --project .
done
