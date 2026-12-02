import shutil
import subprocess
from pathlib import Path
import requests


def check_environment() -> dict[str, str]:
    status = {
        "blender": shutil.which("blender") or "MISSING",
        "ffmpeg": shutil.which("ffmpeg") or "MISSING",
        "ollama_cli": shutil.which("ollama") or "MISSING",
    }
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=2)
        status["ollama_server"] = "ONLINE" if r.status_code == 200 else f"HTTP {r.status_code}"
    except Exception:
        status["ollama_server"] = "OFFLINE"
    return status


def render_with_blender(script_path: Path, frames_dir: Path) -> None:
    frames_dir.mkdir(parents=True, exist_ok=True)
    output_pattern = str(frames_dir / "frame_####")
    cmd = [
        "blender",
        "--background",
        "--python",
        str(script_path),
        "--render-output",
        output_pattern,
        "--render-anim",
    ]
    subprocess.run(cmd, check=True)


def export_mp4(frames_dir: Path, output_mp4: Path, fps: int = 24) -> None:
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(fps),
        "-i",
        str(frames_dir / "frame_%04d.png"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(output_mp4),
    ]
    subprocess.run(cmd, check=True)
