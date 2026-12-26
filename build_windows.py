"""Run on Windows after installing requirements.txt and PyInstaller."""
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw
import math
from vision import MODEL_FILES, ensure_model

for name in MODEL_FILES:
    ensure_model(name)

icon = Image.new("RGBA", (256, 256))
draw = ImageDraw.Draw(icon)
draw.rounded_rectangle((0, 0, 255, 255), radius=55, fill="#153f38")
for i in range(8):
    angle = i * math.pi / 4
    x, y = 128 + 61 * math.cos(angle), 128 + 61 * math.sin(angle)
    draw.ellipse((x-39, y-39, x+39, y+39), fill="#d6f3df")
draw.ellipse((79, 79, 177, 177), fill="#ffbd76")
for x in (111, 145):
    draw.ellipse((x-4, 113, x+4, 125), fill="#153f38")
draw.arc((108, 119, 148, 148), 25, 155, fill="#153f38", width=4)
icon.save("DeskBloom.ico")
args = [
    sys.executable, "-m", "PyInstaller", "--clean", "--noconfirm",
    "--onefile", "--windowed", "--noupx", "--name", "DeskBloom",
    "--icon", "DeskBloom.ico", "--hidden-import", "mediapipe.tasks.c",
    "--collect-binaries", "mediapipe", "--collect-data", "mediapipe",
    "--hidden-import", "PIL._imagingtk",
]
for name in MODEL_FILES:
    args.extend(["--add-data", f"models/{name}:models"])
subprocess.run(args + ["desktop.py"], check=True)
