import os
import glob
from huggingface_hub import hf_hub_download
from rich.console import Console

console = Console()

REPO_ID = "Qwen/Qwen2.5-7B-Instruct-GGUF"
SPLIT_1 = "qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
SPLIT_2 = "qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf"

def clean_14b_models(llm_dir):
    if not os.path.exists(llm_dir):
        return
    fourteen_b_files = glob.glob(os.path.join(llm_dir, "*14b*.gguf")) + glob.glob(os.path.join(llm_dir, "*14B*.gguf"))
    for f in fourteen_b_files:
        try:
            os.remove(f)
            console.print(f"[yellow]Automatically deleted 14B model: {os.path.basename(f)}[/yellow]")
        except:
            pass

def get_model_status(base_dir):
    llm_dir = os.path.join(base_dir, "llm")
    if not os.path.exists(llm_dir):
        return "Not Installed"
        
    part1_path = os.path.join(llm_dir, SPLIT_1)
    part2_path = os.path.join(llm_dir, SPLIT_2)
    
    if os.path.exists(part1_path) and os.path.exists(part2_path):
        if os.path.getsize(part1_path) > 1000000 and os.path.getsize(part2_path) > 1000000:
            return "Ready"
        else:
            return "Error (Corrupted / Incomplete)"
            
    if os.path.exists(part1_path) or os.path.exists(part2_path):
        return "Downloading / Incomplete"
        
    return "Not Installed"

def setup_llm(base_dir, progress=None):
    llm_dir = os.path.join(base_dir, "llm")
    os.makedirs(llm_dir, exist_ok=True)
    
    part1_path = os.path.join(llm_dir, SPLIT_1)
    part2_path = os.path.join(llm_dir, SPLIT_2)
    
    missing_files = []
    if not os.path.exists(part1_path) or os.path.getsize(part1_path) < 1000000:
        missing_files.append(SPLIT_1)
    if not os.path.exists(part2_path) or os.path.getsize(part2_path) < 1000000:
        missing_files.append(SPLIT_2)
        
    if not missing_files:
        console.print(f"[green][OK] Qwen2.5-7B model ready[/green]")
        clean_14b_models(llm_dir)
        return part1_path
        
    console.print(f"[yellow]Downloading Qwen2.5-7B Enhancement Model...[/yellow]")
    if progress:
        progress(0.7, desc="Downloading AI Enhancement Model (~4.6GB)... See console for progress.")
        
    for i, filename in enumerate(missing_files):
        console.print(f"[cyan]Downloading part {i+1} of {len(missing_files)}: {filename}[/cyan]")
        try:
            downloaded_path = hf_hub_download(
                repo_id=REPO_ID,
                filename=filename,
                local_dir=llm_dir,
                local_dir_use_symlinks=False,
                resume_download=True
            )
        except Exception as e:
            console.print(f"[red]Error downloading model part {filename}: {e}[/red]")
            return None
            
    console.print(f"[green][OK] Qwen2.5-7B model ready[/green]")
    clean_14b_models(llm_dir)
    return part1_path
