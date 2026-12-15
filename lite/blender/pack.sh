#!/bin/bash
# GLTF_CLI points at the npm .bin/gltf-transform executable.
set -eu
cd "$(dirname "$0")/.."
temp=$(mktemp -d "${TMPDIR:-/tmp}/izmir-pack.XXXXXX")
trap 'rm -f "$temp/maps.glb" "$temp/result.glb"; rmdir "$temp"' EXIT
cli=${GLTF_CLI:-gltf-transform}
for f in "$@"; do
  "$cli" webp "$f" "$temp/maps.glb" --quality 88
  "$cli" meshopt "$temp/maps.glb" "$temp/result.glb" --level medium --quantize-position 16
  mv "$temp/result.glb" "$f"
done
