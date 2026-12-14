"""Render and encode the four looping README clips. Requires Blender 5.3 and FFmpeg."""

from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
for name in ("rosette", "turbine", "curve", "staircase"):
    subprocess.run(
        [
            sys.argv[1] if len(sys.argv) > 1 else "blender",
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "-P",
            "tools/gallery.py",
            "--",
            name,
            "anim",
        ],
        cwd=root,
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-framerate",
            "12",
            "-i",
            f".cache/{name}/frame_%04d.png",
            "-filter_complex",
            "scale=480:-1:flags=lanczos,split[j][k];[j]palettegen=max_colors=192[p];[k][p]paletteuse=dither=bayer:bayer_scale=3",
            "-loop",
            "0",
            f"images/{name}.gif",
        ],
        cwd=root,
        check=True,
    )
