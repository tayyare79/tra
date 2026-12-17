#!/bin/bash
# Execute with nice -n 10 from the Mac project root. This does not cook or publish.
set -euo pipefail
unset GORUNUR T49_TARGET
export PYTHONDONTWRITEBYTECODE=1
w=work/t49
py=${T49_PYTHON:-work/t48/venv/bin/python}
if (( $(ps -o ni= -p $$) < 10 )); then exec nice -n 10 bash "$0" "$@";fi
mkdir -p "$w"
disk_check() { [[ $(df -k .|tail -1|awk '{print $4}') -gt 35651584 ]]; }
run_ue() {
    local name="$1"
    shift
    disk_check
    zsh Scripts/run.sh "$@" -AllowCommandletRendering -abslog="$PWD/$w/$name-engine.log" >"$w/$name.log" 2>&1
}
disk_check
"$py" Scripts/t49/doku.py
cmp "$w/cc0.sha256" Scripts/t49/cc0.sha256
"$py" Scripts/t49/yerlesim.py
"$py" Scripts/t49/atlas.py
"$py" Scripts/t49/test.py
disk_check
zsh Scripts/compile.sh >"$w/build.log" 2>&1
run_ue mat -run=pythonscript -script="$PWD/Scripts/t49/malzeme.py"
bash Scripts/t49/ayir.sh
run_ue bake -run=T49Bake
test "$(grep -c 'T49 baked .*nanite=1' "$w/bake.log")" = 55
bash Scripts/t49/web.sh
