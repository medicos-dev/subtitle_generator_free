import os
import sys
from rich.console import Console
from src.utils import ensure_directories, check_ffmpeg, get_device_info, clear_temp_folder
from src.audio_extractor import extract_audio
from src.transcriber import transcribe_audio
from src.format_writer import write_subtitles

console = Console()

def main():
    console.print("=================================", style="bold cyan")
    console.print(" OpenSubtitleAI CLI", style="bold cyan")
    console.print("=================================\n", style="bold cyan")

    # Initialization
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # For PyInstaller compatibility, get the true root dir
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    models_dir = os.path.join(base_dir, "models", "whisper")
    temp_dir = os.path.join(base_dir, "temp")
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)

    if not check_ffmpeg():
        sys.exit(1)

    device, compute_type = get_device_info()
    console.print("")

    # Get input
    video_path = console.input("[bold yellow]Enter video path:[/bold yellow] ").strip().strip('"').strip("'")
    
    if not os.path.isfile(video_path):
        console.print("[red]Error: File not found or is not a valid file.[/red]")
        sys.exit(1)
        
    video_dir = os.path.dirname(video_path)
    video_basename = os.path.basename(video_path)
    video_name, _ = os.path.splitext(video_basename)
    
    temp_audio_path = os.path.join(temp_dir, f"{video_name}.wav")
    base_output_path = os.path.join(video_dir, video_name)
    
    console.print("\n[bold cyan]--- Processing Begins ---[/bold cyan]")
    
    # Step 1: Extract Audio
    success = extract_audio(video_path, temp_audio_path)
    if not success:
        sys.exit(1)
        
    # Step 2: Transcribe
    segments, info = transcribe_audio(temp_audio_path, models_dir, device, compute_type)
    if segments is None:
        console.print("[red]Transcription failed.[/red]")
        clear_temp_folder(temp_dir)
        sys.exit(1)
        
    # Step 3: Write Subtitles
    output_files = write_subtitles(segments, base_output_path, formats=["srt", "vtt", "txt", "json"])
    
    # Step 4: Cleanup
    clear_temp_folder(temp_dir)
    
    if output_files:
        console.print("\n=================================", style="bold green")
        console.print(" Transcription Complete", style="bold green")
        console.print("=================================\n", style="bold green")
        for f in output_files:
            console.print(f"Saved: [bold]{f}[/bold]")
    else:
        console.print("\n[red]Failed to generate Subtitles.[/red]")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[yellow]Process interrupted by user.[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]An unexpected error occurred: {e}[/red]")
        sys.exit(1)
