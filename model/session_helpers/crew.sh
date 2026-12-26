S=${FENNEK_TMP}; W="timeout 60 $S/pv/Scripts/python.exe ${FENNEK_WS}/Andx_Fennek/tools/workbench.py"
bash $S/t1.sh 2>&1 | grep -v SCRIPT | cut -c1-220; $W tool user "-3 0 -3.5" >/dev/null
for i in 0 1 2; do $W tool crew $i >/dev/null; sleep 2; done; $W tool act 0; $W tool act 2; sleep 3
bash $S/six.sh $1 <<'E' 2>&1 | tail -2
-4.2 2.2 4.2 0 1.1 0 40
4.2 2.2 2.8 0 1.1 -0.3 40
0 1.65 1.5 0 1.0 -0.4 85
0.5 1.5 1.35 -0.35 1.0 0.2 85
-0.5 1.45 0.55 0.1 1.05 2 80
0 4.5 -0.2 0 1 0 45
E
