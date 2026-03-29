"""Build a standalone executable using PyInstaller.

Usage:
    python scripts/build_exe.py

Output:
    dist/TempleRunController.exe  (Windows)
    dist/TempleRunController      (macOS / Linux)
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure pyinstaller is available
try:
    import PyInstaller.__main__ as pyi
except ImportError:
    print("PyInstaller not found.  Install it: pip install pyinstaller")
    sys.exit(1)

ROOT = Path(__file__).parent.parent

# Data files to bundle (source;dest_inside_bundle)
separator = ";" if sys.platform == "win32" else ":"
add_data = [
    f"{ROOT / 'config'}{separator}config",
    f"{ROOT / 'assets'}{separator}assets",
]

args = [
    str(ROOT / "main.py"),
    "--onefile",
    "--windowed",
    "--name=TempleRunController",
    "--distpath", str(ROOT / "dist"),
    "--workpath", str(ROOT / "build"),
    "--specpath", str(ROOT / "build"),
]

for d in add_data:
    args += ["--add-data", d]

# Optional: add icon if present
icon_path = ROOT / "assets" / "icons" / "app_icon.ico"
if icon_path.exists():
    args += ["--icon", str(icon_path)]

print("Building executable…")
print("Args:", " ".join(args))
pyi.run(args)
print("\nDone!  Output: dist/TempleRunController")
