#!/bin/bash
# Alt betiklerde nice değerini tekrar tekrar artırma.
if [ "$(ps -o nice= -p "$$")" -lt 10 ]; then
  /usr/bin/renice 10 -p "$$" >/dev/null || exit 1
fi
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
    "$UE_ROOT/Engine/Binaries/Mac/UnrealEditor-Cmd" "$U" \
      -run=pythonscript -script="$P/Browser/scene.py" -nullrhi -nop4 -RenderOffscreen -unattended -nosplash -nosound -stdout ;;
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
      -unattended -utf8output -nop4 -AdditionalCookerOptions="-RenderOffscreen -unattended -nosplash -nosound"
    launcher="$P/Browser/work/archive/play-kordon.sh"
    if [[ -f "$launcher" ]]; then
      # UAT writes a command that would open the default browser.
      python3 - "$launcher" <<'PYTHON'
from pathlib import Path
import sys
p = Path(sys.argv[1])
s = p.read_text()
if " --open " in s:
    start = s.index('case "$0"')
    end = s.index(' --open ')
    body = s[start:end].replace('exec "$PY"', 'exec nice -n 10 "$PY"')
    p.write_text("#!/bin/sh\n# Yerel sunucu. Tarayıcı açılmaz. Ctrl+C ile durdur.\n" + body + "\n")
PYTHON
    fi ;;
  *) echo 'bash Browser/build.sh editor|wasm|scene|pack' >&2; exit 2 ;;
esac
