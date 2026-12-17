#!/bin/bash
set -euo pipefail
unset GORUNUR
export T49_TARGET=web
[[ $(df -k . | tail -1|awk '{print $4}') -gt 32505856 ]]
zsh Scripts/run.sh -run=pythonscript -script="$PWD/Scripts/t49/malzeme.py" -AllowCommandletRendering -abslog="$PWD/work/t49/webmat-engine.log" >work/t49/webmat.log 2>&1
zsh Scripts/run.sh -run=T49Bake -Web49 -AllowCommandletRendering -abslog="$PWD/work/t49/webmesh-engine.log" >work/t49/webmesh.log 2>&1
test "$(grep -c 'T49 baked .*nanite=0' work/t49/webmesh.log)" = 55
web=../izmir-kurye-web
mkdir -p "$web/Content/Genis/T49Web"
for f in V6/Blok{Gundogdu,Cumhuriyet,Bulvar,Konak} Sokak/IskeleYeni;do
 cp -p "Content/$f.uasset" "$web/Content/$f.uasset"
done
for f in Content/Genis/T49Web/*.uasset;do
 mv "$f" "$web/$f"
done
rmdir Content/Genis/T49Web
