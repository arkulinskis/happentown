"""One time: python tools/morning/setup.py -> a private Python for the morning run and the desktop button "Update HappenTown"."""
import os
import pathlib
import subprocess
import sys
import venv

TOOLS = pathlib.Path(__file__).resolve().parent.parent
HOME = pathlib.Path(os.environ["LOCALAPPDATA"]) / "HappenTown"
PACKAGES = ["requests==2.*", "beautifulsoup4==4.*", "pymupdf==1.*"]


def main():
    env = HOME / "venv"
    if not (env / "Scripts" / "pythonw.exe").exists():
        venv.create(env, with_pip=True)
    subprocess.run([str(env / "Scripts" / "python.exe"), "-m", "pip", "install", "-q", "--disable-pip-version-check", *PACKAGES], check=True)
    icon = HOME / "happentown.ico"
    png = TOOLS.parent / "theme" / "assets" / "icon-180.png"
    if png.exists():
        subprocess.run([str(env / "Scripts" / "python.exe"), "-c",
                        "import sys,struct,pathlib;d=pathlib.Path(sys.argv[1]).read_bytes();"
                        "pathlib.Path(sys.argv[2]).write_bytes(struct.pack('<HHHBBBBHHII',0,1,1,180,180,0,0,1,32,len(d),22)+d)",
                        str(png), str(icon)], check=True)
    script = ("$w=New-Object -ComObject WScript.Shell;"
              "$s=$w.CreateShortcut((Join-Path $w.SpecialFolders('Desktop') 'Update HappenTown.lnk'));"
              "$s.TargetPath=$env:HT_EXE;$s.Arguments='-m morning.app';$s.WorkingDirectory=$env:HT_DIR;"
              "if(Test-Path $env:HT_ICON){$s.IconLocation=$env:HT_ICON};$s.Save();$s.FullName")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", script], check=True, capture_output=True, text=True,
                       env=dict(os.environ, HT_EXE=str(env / "Scripts" / "pythonw.exe"), HT_DIR=str(TOOLS), HT_ICON=str(icon)))
    print("Ready: " + r.stdout.strip())


if __name__ == "__main__":
    sys.exit(main())
