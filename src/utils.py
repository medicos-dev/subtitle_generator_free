import os
import shutil
import torch
from rich.console import Console

console = Console()

def ensure_directories(base_path):
    dirs = [
        os.path.join(base_path, "models", "whisper"),
        os.path.join(base_path, "temp"),
        os.path.join(base_path, "outputs")
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    return dirs

def check_ffmpeg():
    if shutil.which("ffmpeg") is None:
        console.print("[red]Error: FFmpeg is not installed or not in PATH.[/red]")
        console.print("Please install FFmpeg to extract audio from videos.")
        return False
    return True

def get_device_info():
    if torch.cuda.is_available():
        device = "cuda"
        compute_type = "float16"
        console.print("[green]GPU detected.[/green]")
        console.print("Using Faster Whisper Large V3 Turbo with CUDA (float16).")
    else:
        device = "cpu"
        compute_type = "int8"
        console.print("[yellow]GPU not detected.[/yellow]")
        console.print("Using CPU mode (int8). This may be slower.")
    return device, compute_type

def clear_temp_folder(temp_dir):
    try:
        for filename in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, filename)
            if os.path.isfile(file_path):
                os.unlink(file_path)
    except Exception as e:
        console.print(f"[yellow]Warning: Could not clear temp folder: {e}[/yellow]")
