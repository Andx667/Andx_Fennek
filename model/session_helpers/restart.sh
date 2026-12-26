# restart.sh : close the Workbench that I started (own settings file in its command line) and its crash window, start it again
S=${FENNEK_TMP}
powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process | ? { (\$_.Name -like 'ArmaReforgerWorkbench*' -and \$_.CommandLine -match 'Andx_Fennek_workbench.ini') -or (\$_.Name -like 'CrashReporter*' -and (\$_.CommandLine + \$_.ExecutablePath) -match 'Reforger') } | % { Stop-Process -Id \$_.ProcessId }; Start-Sleep 3"
cd ${FENNEK_WS}/Andx_Fennek; timeout 200 $S/pv/Scripts/python.exe tools/workbench.py start
