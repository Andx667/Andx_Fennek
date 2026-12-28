#!/bin/bash
# Only the guns: models, bakes, textures, manifest. About a minute, the vehicle stays as it is. Close the Workbench first. Usage: bash build_guns.sh <blender.exe> <python> [guns, default all]
cd "$(dirname "$0")" || exit 1; B="$1"; P="$2"; shift 2; GUNS="${*:-M2 MG3 MG5 GMW}"; W="$(pwd -W 2>/dev/null || pwd)"; L=export/logs; mkdir -p $L
one(){ "$B" -b --factory-startup -P "$W/build_guns.py" -- $1 > $L/build_$1.txt 2>&1; "$B" -b "$W/export/gun_$1.blend" -P "$W/bake_guns.py" -- $1 > $L/gun_$1.txt 2>&1; "$P" make_gun_textures.py export/Textures $1; }
n=0; for g in $GUNS; do one $g & n=$((n+1)); [ $((n%2)) = 0 ] && wait; done; wait
"$P" merge_guns.py; grep -hE "^SHEET|^GUN|Error|Traceback" $L/build_{M2,MG3,MG5,GMW}.txt $L/gun_{M2,MG3,MG5,GMW}.txt | grep -v HIP
