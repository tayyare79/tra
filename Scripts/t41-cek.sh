#!/bin/zsh
# t41 önce ve sonra kareleri. Bakışlar work/t41/bakis.txt. Kullanım: zsh Scripts/t41-cek.sh once|sonra [ek seçenek]
set -eu
cd "${0:A:h:h}"
onek=${1:?once ya da sonra}
shift
mkdir -p renders/t41/ham
zsh Scripts/run.sh /Game/Maps/Kordon -game -metal -windowed -ResX=1920 -ResY=1080 -ForceRes -KuryeCekim "-T41Foto=$onek" -UseFixedTimeStep -FPS=30 -NoVSync "$@"
