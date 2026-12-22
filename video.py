"""Export a StickCue script to MP4 with optional music or narration."""
import argparse
import subprocess
import tempfile
from pathlib import Path

from imageio_ffmpeg import get_ffmpeg_exe
from stickcue import render


def export(script, output, audio=None):
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ValueError("Choose a new .mp4 filename")
    with tempfile.TemporaryDirectory() as tmp:
        gif = Path(tmp) / "animation.gif"
        render(script.read_text(encoding="utf8"), gif)
        cmd = [get_ffmpeg_exe(), "-loglevel", "error", "-nostdin", "-n",
               "-ignore_loop", "1", "-i", str(gif)]
        if audio:
            cmd += ["-i", str(audio.resolve()), "-map", "0:v", "-map", "1:a:0",
                    "-af", "apad", "-shortest", "-c:a", "aac"]
        cmd += ["-vf", "fps=25,format=yuv420p", "-c:v", "libx264",
                "-movflags", "+faststart", str(output.resolve())]
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--audio", type=Path)
    args = parser.parse_args()
    try:
        export(args.script, args.output, args.audio)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
