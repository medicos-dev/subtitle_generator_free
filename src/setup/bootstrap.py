import os
import sys
import importlib.util
import torch
from rich.console import Console
from src.setup.ffmpeg_manager import setup_ffmpeg
from src.setup.model_manager import setup_model

console = Console()

def verify_dependencies():
    console.print("\n[bold]Verifying Core Dependencies...[/bold]")
    
    required_packages = {
        "gradio": "gradio",
        "faster_whisper": "faster-whisper",
        "ctranslate2": "ctranslate2",
        "psutil": "psutil",
        "ffmpeg": "ffmpeg-python",
        "rich": "rich",
        "huggingface_hub": "huggingface_hub"
    }
    
    missing = []
    for module_name, package_name in required_packages.items():
        if importlib.util.find_spec(module_name) is None:
            console.print(f"[red][ERROR] Missing: {package_name}[/red]")
            missing.append(package_name)
        else:
            console.print(f"[green][OK] {package_name}[/green]")
            
    if missing:
        console.print(f"\n[red]CRITICAL ERROR: {len(missing)} core dependencies are missing.[/red]")
        console.print("[yellow]Please run 'pip install -r requirements.txt' to fix this.[/yellow]")
        sys.exit(1)
        
    # Check optional llama_cpp
    if importlib.util.find_spec("llama_cpp") is None:
        console.print("[yellow][OPTIONAL] llama-cpp-python missing (AI Enhancement disabled)[/yellow]")
    else:
        console.print("[green][OK] llama-cpp-python (AI Enhancement enabled)[/green]")

def run_bootstrap():
    console.print("\n[bold cyan]--- OpenSubtitleAI Bootstrapper ---[/bold cyan]")
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
        
    # Ensure all core directories exist
    dirs_to_create = ["logs", "temp", "outputs"]
    for d in dirs_to_create:
        os.makedirs(os.path.join(base_dir, d), exist_ok=True)
        
    console.print(f"Python Version: {sys.version.split(' ')[0]}")
    
    # Step 0: Verify dependencies fast-fail
    verify_dependencies()
    
    # Step 0.5: Verify CUDA Strict Requirement
    console.print("\n[bold]Verifying Hardware...[/bold]")
    if not torch.cuda.is_available():
        console.print("[red]CRITICAL ERROR: CUDA is unavailable![/red]")
        console.print("[yellow]This application requires an NVIDIA GPU to run locally.[/yellow]")
        sys.exit(1)
    else:
        console.print("[green][OK] CUDA Available[/green]")
        console.print(f"[green][OK] GPU: {torch.cuda.get_device_name(0)}[/green]")
    
    # Step 1: Verify / Setup FFmpeg
    if not setup_ffmpeg(base_dir):
        console.print("[red]Critical Error: FFmpeg setup failed. Application cannot proceed.[/red]")
        sys.exit(1)
        
    # Step 2: Verify / Setup AI Model
    if not setup_model(base_dir):
        console.print("[red]Critical Error: Model setup failed. Check your internet connection.[/red]")
        sys.exit(1)
        
    console.print("[bold green]--- Bootstrapping Complete. Starting App... ---[/bold green]\n")
