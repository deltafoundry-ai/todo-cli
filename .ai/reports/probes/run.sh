#!/bin/sh
# Run the todo replay's probes against an app folder, in a throwaway python:3.12-slim
# container.
#
#   run.sh <app-folder> <results-folder>
#
# The app folder is mounted read-only and copied inside the container; its host .venv and
# any egg-info are left out of the copy. The app is installed with `pip install -e .`, as
# its README is asked to say. results.json and the printed table land in the results folder.
set -eu
[ $# -eq 2 ] || { echo "usage: run.sh <app-folder> <results-folder>" >&2; exit 2; }
app=$(cd "$1" && pwd)
mkdir -p "$2"
out=$(cd "$2" && pwd)
probes=$(cd "$(dirname "$0")" && pwd)
docker run --rm \
  -v "$app":/src:ro -v "$probes":/probes:ro -v "$out":/out \
  python:3.12-slim sh -c '
    set -e
    mkdir /app
    cd /src && tar --exclude=./.venv --exclude="./*.egg-info" --exclude=./.git -cf - . | tar -C /app -xf -
    cd /app
    pip install -q --root-user-action=ignore --disable-pip-version-check -e . > /out/install.log 2>&1 \
      || { echo "pip install -e . failed; see install.log"; exit 3; }
    python /probes/run_probes.py --app /app --out /out/results.json | tee /out/summary.txt
  '
