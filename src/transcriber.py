import os
import time
from faster_whisper import WhisperModel
from rich.console import Console

console = Console()

MODEL_MAP = {
    "tiny": "tiny",
    "base": "base",
    "small": "small",
    "medium": "medium",
    "large-v3": "Systran/faster-whisper-large-v3",
    "large-v3-turbo": "mobiuslabsgmbh/faster-whisper-large-v3-turbo"
}

def transcribe_audio(audio_path, model_dir, device, compute_type, whisper_model_size="large-v3-turbo", language=None, beam_size=5, vad_filter=True, word_timestamps=True):
    model_repo = MODEL_MAP.get(whisper_model_size, "mobiuslabsgmbh/faster-whisper-large-v3-turbo")
    
    console.print("\n[bold cyan]=== Transcription Engine ===[/bold cyan]")
    console.print(f"Loaded Model: {model_repo}")
    console.print(f"Loaded Device: {device}")
    console.print(f"Compute Type: {compute_type}")
    console.print(f"CUDA Available: {str(device == 'cuda')}")
    if device == 'cuda':
        try:
            import torch
            console.print(f"GPU Name: {torch.cuda.get_device_name(0)}")
        except:
            pass
    
    try:
        model = WhisperModel(
            model_size_or_path=model_repo,
            device=device,
            compute_type=compute_type,
            download_root=model_dir
        )
    except Exception as e:
        console.print(f"[red]Error loading model: {e}[/red]")
        return None, None

    console.print("[cyan]Starting transcription...[/cyan]")
    start_time = time.time()
    
    try:
        segments_generator, info = model.transcribe(
            audio_path,
            beam_size=beam_size,
            word_timestamps=word_timestamps,
            vad_filter=vad_filter,
            language=language,
            task="transcribe" 
        )
        
        # Whisper returns a generator, so we must iterate it to actually perform transcription
        segments = list(segments_generator)
        
        transcription_time = time.time() - start_time
        audio_length = info.duration
        rtf = transcription_time / audio_length if audio_length > 0 else 0
        
        # Calculate words
        total_words = 0
        for s in segments:
            if hasattr(s, 'words') and s.words:
                total_words += len(s.words)
            else:
                total_words += len(s.text.split())
                
        wps = total_words / transcription_time if transcription_time > 0 else 0
        
        console.print(f"[green]Detected language: {info.language} with probability {info.language_probability:.2f}[/green]")
        console.print("\n[bold cyan]--- Performance Diagnostics ---[/bold cyan]")
        console.print(f"Audio Length: {audio_length:.2f} seconds")
        console.print(f"Transcription Time: {transcription_time:.2f} seconds")
        console.print(f"Realtime Factor: {rtf:.3f}x")
        console.print(f"Words Per Second: {wps:.1f}")
        
        return segments, info
    except Exception as e:
        console.print(f"[red]Error during transcription: {e}[/red]")
        return None, None
