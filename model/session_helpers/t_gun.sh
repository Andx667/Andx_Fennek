# t_gun.sh prefab gunner-seat zones... : aims at every "lid:yaw" with the lid closed, then open; prints where the gun ends up
S=${FENNEK_TMP}; source $S/fn.sh; bash $S/player.sh "$1" "$2"; shift 2
aim(){ $W tool gun "aim $1 0" >/dev/null; sleep ${2:-2}; $W tool gun | grep -oE "aim <[^>]*> wanted <[^>]*>" | head -1; }
for z in "$@"; do lid=${z%%:*}; y=${z##*:}; $W tool signal "Fennek_Hatch_$lid 0" >/dev/null; echo "$lid closed, asked $y: $(aim 0) -> $(aim $y)"
aim 0 >/dev/null; echo "  lid: $($W tool signal "Fennek_Hatch_$lid 1")"; sleep 2; echo "  open, asked $y: $(aim $y)"; $W tool signal "Fennek_Hatch_$lid 0" >/dev/null; sleep 2; aim $y >/dev/null; $W tool signal "Fennek_Hatch_$lid 1" >/dev/null; sleep 2; echo "  opened next to the gun: $($W tool gun | grep -oE "aim <[^>]*>" | head -1)"; $W tool signal "Fennek_Hatch_$lid 0" >/dev/null; done
