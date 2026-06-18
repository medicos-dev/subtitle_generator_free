import os
import sys
import zipfile
import requests
import shutil
from rich.console import Console

console = Console()

FFMPEG_URL = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"

def setup_ffmpeg(base_dir):
    runtime_dir = os.path.join(base_dir, "runtime", "ffmpeg")
    bin_dir = os.path.join(runtime_dir, "bin")
    ffmpeg_exe = os.path.join(bin_dir, "ffmpeg.exe")
    
    os.makedirs(bin_dir, exist_ok=True)
    
    # 1. Check if FFmpeg exists globally
    if shutil.which("ffmpeg") is not None:
        console.print("[green]Global FFmpeg detected.[/green]")
        return True
        
    # 2. Check if local FFmpeg exists
    if os.path.exists(ffmpeg_exe):
        os.environ["PATH"] += os.pathsep + bin_dir
        return True
        
    console.print("[yellow]FFmpeg not found. Downloading official portable build...[/yellow]")
    
    zip_path = os.path.join(runtime_dir, "ffmpeg.zip")
    
    try:
        # Download
        response = requests.get(FFMPEG_URL, stream=True)
        response.raise_for_status()
        
        with open(zip_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                
        console.print("[cyan]Extracting FFmpeg...[/cyan]")
        
        # Extract specific file
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            for file_info in zip_ref.infolist():
                if file_info.filename.endswith('ffmpeg.exe'):
                    file_info.filename = os.path.basename(file_info.filename)
                    zip_ref.extract(file_info, bin_dir)
                    break
                    
        os.remove(zip_path)
        console.print("[green]FFmpeg downloaded and installed successfully to runtime![/green]")
        
        os.environ["PATH"] += os.pathsep + bin_dir
        return True
        
    except Exception as e:
        console.print(f"[red]Error downloading FFmpeg: {e}[/red]")
        return False
