import os
from huggingface_hub import snapshot_download
from rich.console import Console

console = Console()

MODEL_REPO = "mobiuslabsgmbh/faster-whisper-large-v3-turbo"

def setup_model(base_dir):
    models_dir = os.path.join(base_dir, "models", "whisper")
    os.makedirs(models_dir, exist_ok=True)
    
    # We use a simple check to see if the default model exists
    # If users select other models in the UI, faster-whisper will download them natively.
    model_bin = os.path.join(models_dir, "model.bin")
    config_json = os.path.join(models_dir, "config.json")
    
    if os.path.exists(model_bin) and os.path.exists(config_json):
        console.print(f"[green]Default model ({MODEL_REPO}) found locally.[/green]")
        return True
        
    console.print(f"[yellow]Downloading default model: {MODEL_REPO}...[/yellow]")
    console.print("This may take a while but supports resuming if interrupted.")
    
    try:
        snapshot_download(
            repo_id=MODEL_REPO,
            local_dir=models_dir,
            local_dir_use_symlinks=False,
            resume_download=True,
            max_workers=4
        )
        console.print("[green]Default Model downloaded successfully![/green]")
        return True
        
    except Exception as e:
        console.print(f"[red]Error downloading model: {e}[/red]")
        return False
