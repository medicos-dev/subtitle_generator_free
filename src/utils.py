import os
import shutil
import torch
from rich.console import Console

console = Console()

def ensure_directories(base_path):
    dirs = [
        os.path.join(base_path, "models", "whisper"),
        os.path.join(base_path, "temp"),
        os.path.join(base_path, "outputs"),
        os.path.join(base_path, "releases"),
        os.path.join(base_path, "assets"),
        os.path.join(base_path, "docs"),
        os.path.join(base_path, "examples"),
        os.path.join(base_path, "tests"),
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    return dirs

def check_ffmpeg():
    if shutil.which("ffmpeg") is None:
        console.print("[red]Error: FFmpeg is not installed or not in PATH.[/red]")
        return False
    return True

def get_device_info():
    if torch.cuda.is_available():
        device = "cuda"
        compute_type = "float16"
        gpu_name = torch.cuda.get_device_name(0)
        console.print("[green]CUDA Available: True[/green]")
        console.print(f"[green]GPU Detected: {gpu_name}[/green]")
        console.print("Device selected for Faster-Whisper: cuda")
        console.print("Compute type selected: float16")
    else:
        device = "cpu"
        compute_type = "int8"
        console.print("[yellow]CUDA Available: False[/yellow]")
        console.print("[yellow]GPU not detected. Falling back to CPU.[/yellow]")
        console.print("Device selected for Faster-Whisper: cpu")
        console.print("Compute type selected: int8")
    return device, compute_type

def clear_temp_folder(temp_dir):
    try:
        for filename in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, filename)
            if os.path.isfile(file_path):
                os.unlink(file_path)
    except Exception as e:
        console.print(f"[yellow]Warning: Could not clear temp folder: {e}[/yellow]")
