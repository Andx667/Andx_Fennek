#!/bin/bash
# Renders every picture of the user guide into Andx_Fennek/docs/images. Usage: bash render_guide.sh <blender.exe> <python with Pillow> [view=name ...]
cd "$(dirname "$0")" || exit 1; B="$1"; P="$2"; shift 2; OUT=../Andx_Fennek/docs/images; mkdir -p $OUT
[ $# -gt 0 ] || set -- mast=mast hatches=hatches reel=reel tripod=tripod winch=winch sign=sign doors=doors weapon_GMW=weapon-gmw weapon_MG3=weapon-mg3 weapon_M2=weapon-m2 paint_Flecktarn=paint-flecktarn paint_Green=paint-green paint_Tropentarn=paint-tropentarn paint_Winter=paint-winter cover=cover inside_console=console inside_commander=console-gunner a2_front=a2-front a2_rear=a2-rear jfst_mast_MG3=jfst jfst_rear_MG3=jfst-rear pi_roof_MG3=pionier-roof pia2_M2=pionier-1a2 weapon_MG5=weapon-mg5 bosa=ground-sensor
for v in "$@"; do
  "$B" -b --factory-startup -P render_hq.py -- ${v%%=*} ${W:-1400} ${N:-64} _g 2>&1 | grep -E "Error:|line [0-9]|HQ saved"
  "$P" -c "from PIL import Image;import sys;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2],quality=86,optimize=True,progressive=True)" renders/hq_${v%%=*}_g.png $OUT/${v##*=}.jpg
done
