' Launch J.A.R.V.I.S. 2.0 silently on Windows with zero terminal window
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "pythonw.exe main.py", 0, False
