#!/bin/bash
set -euo pipefail
unset GORUNUR
[[ $(df -k .|tail -1|awk '{print $4}') -gt 32505856 ]]
for base in . ../izmir-kurye-web; do
 for f in V6/Blok{Gundogdu,Cumhuriyet,Bulvar,Konak} Sokak/IskeleYeni; do
  backup="$base/work/t49/original/$f.uasset"
  mkdir -p "$(dirname "$backup")"
  [[ -e "$backup" ]] || cp -p "$base/Content/$f.uasset" "$backup"
 done
done
zsh Scripts/run.sh -run=T49Bake -Strip49 -nullrhi -abslog="$PWD/work/t49/strip-engine.log" >work/t49/strip.log 2>&1
grep 'T49 strip' work/t49/strip.log
