# view.sh name "cam" : fresh spawn + picture
cd ${FENNEK_WS}/Andx_Fennek; S=${FENNEK_TMP}; P=$S/pv/Scripts/python.exe; W="timeout 60 $P tools/workbench.py"
$W tool cam "$2" >/dev/null; sleep 1.5; $W tool shot "$1" >/dev/null; sleep 1; cp "$HOME/Documents/My Games/ArmaReforgerWorkbench/profile/$1.png" $S/
