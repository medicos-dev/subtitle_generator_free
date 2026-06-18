import os
import ffmpeg
from rich.console import Console

console = Console()

def extract_audio(video_path, output_audio_path):
    try:
        console.print(f"[cyan]Extracting audio from {os.path.basename(video_path)}...[/cyan]")
        if os.path.exists(output_audio_path):
            os.remove(output_audio_path)
            
        (
            ffmpeg
            .input(video_path)
            .output(output_audio_path, acodec='pcm_s16le', ac=1, ar='16k', loglevel='error')
            .run(capture_stdout=True, capture_stderr=True)
        )
        console.print("[green]Audio extracted successfully.[/green]")
        return True
    except ffmpeg.Error as e:
        console.print("[red]Error extracting audio using FFmpeg.[/red]")
        if e.stderr:
            console.print(f"[red]{e.stderr.decode('utf8')}[/red]")
        return False
    except Exception as e:
        console.print(f"[red]Unexpected error extracting audio: {e}[/red]")
        return False
