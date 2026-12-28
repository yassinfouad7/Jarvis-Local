"""Optional desktop shortcut for this checkout. Leaves existing Jarvis shortcuts untouched."""
from pathlib import Path
import win32com.client
from win32com.shell import shell as folders, shellcon
base=Path(__file__).resolve().parents[1]
shell=win32com.client.Dispatch('WScript.Shell')
dest=Path(folders.SHGetFolderPath(0,shellcon.CSIDL_DESKTOPDIRECTORY,0,0))/"Jarvis Local Beta.lnk"
if dest.exists():raise SystemExit(f"Shortcut already exists: {dest}")
link=shell.CreateShortcut(str(dest))
link.TargetPath=str(base/'work/runtime/Scripts/pythonw.exe')
link.Arguments='"'+str(base/'app/Jarvis.pyw')+'"'
link.WorkingDirectory=str(base)
if (base/'app/Jarvis-HUD.ico').exists():link.IconLocation=str(base/'app/Jarvis-HUD.ico')+',0'
link.Description="Jarvis Local 0.9.0-beta.2"
link.Save()
print("Created",dest)
