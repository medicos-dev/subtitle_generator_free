import os
from faster_whisper import WhisperModel
from rich.console import Console

console = Console()

def transcribe_audio(audio_path, model_dir, device, compute_type):
    model_size = "mobiuslabsgmbh/faster-whisper-large-v3-turbo"
    
    console.print("[cyan]Loading Faster-Whisper model...[/cyan]")
    console.print(f"Model: {model_size}")
    console.print(f"Download Directory: {model_dir}")
    
    try:
        model = WhisperModel(
            model_size_or_path=model_size,
            device=device,
            compute_type=compute_type,
            download_root=model_dir
        )
    except Exception as e:
        console.print(f"[red]Error loading model: {e}[/red]")
        return None, None

    console.print("[cyan]Starting transcription...[/cyan]")
    try:
        segments, info = model.transcribe(
            audio_path,
            beam_size=5,
            word_timestamps=True,
            vad_filter=True,
            language=None # Auto-detect
        )
        
        console.print(f"[green]Detected language: {info.language} with probability {info.language_probability:.2f}[/green]")
        return segments, info
    except Exception as e:
        console.print(f"[red]Error during transcription: {e}[/red]")
        return None, None
