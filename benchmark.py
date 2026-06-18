import os
import urllib.request
import time
from rich.console import Console
from rich.table import Table
from src.utils import get_device_info
from src.transcriber import transcribe_audio

console = Console()

import wave
import struct
import math

AUDIO_PATH = "test_audio.wav"

def generate_sample():
    if not os.path.exists(AUDIO_PATH):
        console.print("[yellow]Generating sample audio for benchmarking...[/yellow]")
        sample_rate = 16000
        duration = 5.0 # seconds
        frequency = 440.0 # Hz
        
        with wave.open(AUDIO_PATH, 'w') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            
            for i in range(int(sample_rate * duration)):
                value = int(32767.0 * math.sin(2.0 * math.pi * frequency * i / sample_rate))
                data = struct.pack('<h', value)
                wav_file.writeframesraw(data)
    return AUDIO_PATH

def run_benchmark():
    console.print("\n[bold magenta]--- OpenSubtitleAI Benchmark Mode ---[/bold magenta]")
    
    device, compute_type = get_device_info()
    console.print(f"Device: {device} | Compute: {compute_type}")
    
    models = ["tiny", "base", "small", "medium", "large-v3-turbo"]
    audio_file = generate_sample()
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(base_dir, "models", "whisper")
    os.makedirs(models_dir, exist_ok=True)
    
    results = []
    
    for model in models:
        console.print(f"\n[bold yellow]>>> Testing {model}...[/bold yellow]")
        
        try:
            start_time = time.time()
            segments, info = transcribe_audio(
                audio_file, 
                models_dir, 
                device, 
                compute_type,
                whisper_model_size=model
            )
            
            if segments is None:
                results.append((model, "FAILED", "-", "-"))
                continue
                
            duration = time.time() - start_time
            rtf = duration / info.duration if info.duration > 0 else 0
            
            words = sum(len(s.words) if hasattr(s, 'words') and s.words else len(s.text.split()) for s in segments)
            wps = words / duration if duration > 0 else 0
            
            results.append((model, f"{duration:.2f}s", f"{rtf:.2f}x", f"{wps:.1f}"))
            
        except Exception as e:
            console.print(f"[red]Error benchmarking {model}: {e}[/red]")
            results.append((model, "ERROR", "-", "-"))
            
    console.print("\n")
    table = Table(title="Benchmark Results (RTX 2050)")
    table.add_column("Model", justify="left", style="cyan", no_wrap=True)
    table.add_column("Total Time", justify="right", style="green")
    table.add_column("Realtime Factor", justify="right", style="magenta")
    table.add_column("Words/Sec", justify="right", style="yellow")
    
    for r in results:
        table.add_row(*r)
        
    console.print(table)
    
if __name__ == "__main__":
    run_benchmark()
