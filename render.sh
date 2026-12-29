#!/bin/sh
# Default renderer entrypoint: Chand Eze v18 (Blender).
set -eu
HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
exec "$HERE/render_v18.sh" "$@"
