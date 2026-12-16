#!/bin/bash
# Yalnız yerel, içeriği hazırlanmış bakımcı kopyası için.
set -euo pipefail
cd "$(dirname "$0")/.."
P=$PWD
: "${UE_ROOT:?UE 5.9 kaynak kökü gerekli}"
: "${WASM_EMSDK_ROOT:?Wasm SDK ortamını yükle}"
UE_ROOT=$(cd "$UE_ROOT" && pwd)
B="$UE_ROOT/Engine/Build/BatchFiles"
U="$P/Kordon.uproject"
build() { "$B/Mac/Build.sh" "$@" -Project="$U"; }
export TRA_VERSION=${TRA_VERSION:-t38}
case "$TRA_VERSION" in
  t38|t38-anitli) ;;
  *) echo 'Beklenmeyen TRA_VERSION' >&2; exit 2 ;;
esac
case "${1:-}" in
  editor) build KordonEditor Mac Development ;;
  wasm) build Kordon Wasm Shipping ;;
  scene)
    "$UE_ROOT/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$U" \
      -run=pythonscript -script="$P/Browser/scene.py" -nullrhi -nosound -unattended -nop4 -nosplash -stdout ;;
  pack)
    for dir in Fab/V4 Fab/V5 Fab/KordonRuntime Modeller Sokak V6 Genis Malzeme German_Shepherd_3D_Model; do
      [[ -d "Content/$dir" ]] || { echo "Yerel içerik eksik: Content/$dir" >&2; exit 1; }
    done
    [[ ! -e Browser/work/archive ]] || { echo "Önce eski arşivi ayrı bir yere taşı." >&2; exit 1; }
    # V6 her koşulda pişer. Varsayılan çalışma kopyasında özel kaide bulunmamalı.
    if [[ "$TRA_VERSION" == t38 && -e Content/V6/AtliAnit.uasset ]]; then
      echo 'Anıtsız derleme için özel anıt dosyalarını çalışma kopyasının dışında tut.' >&2
      exit 1
    fi
    "$B/RunUAT.sh" BuildCookRun -project="$U" -platform=Wasm -clientconfig=Shipping \
      -skipbuild -nocompileeditor -cook -stage -pak -iostore -package -archive \
      -archivedirectory="$P/Browser/work/archive" \
      -map=/Game/Maps/KordonWeb+/Game/Maps/BlokGundogdu+/Game/Maps/BlokCumhuriyet+/Game/Maps/BlokBulvar+/Game/Maps/BlokKonak \
      -unattended -utf8output -nop4 ;;
  *) echo 'bash Browser/build.sh editor|wasm|scene|pack' >&2; exit 2 ;;
esac
